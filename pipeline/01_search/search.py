"""Run a search and add what it finds to the references. Calls no model.

  python pipeline/01_search/search.py focused --count   how many hits, without adding anything
  python pipeline/01_search/search.py focused           add the hits

The searches are in config/default.yaml under `search`. Each hit becomes a reference, or a found_by line if the blob has
it already. Every run adds a row to data/01_search/searches.csv and its hits to data/01_search/hits.csv.
"""

import argparse
import csv
import json
import sys
import urllib.parse
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline import references as R  # noqa: E402

CONFIG = ROOT / "config" / "default.yaml"
OUT = ROOT / "data" / "01_search"


def pubmed(query: str) -> list:
    q = urllib.parse.urlencode({"db": "pubmed", "term": query, "retmode": "json", "retmax": 9999})
    r = json.loads(R._get(f"{R.EUTILS}esearch.fcgi?{q}"))["esearchresult"]
    problems = {k: v for part in ("errorlist", "warninglist") for k, v in r.get(part, {}).items() if v}
    if "ERROR" in r or problems:
        raise SystemExit(f"PubMed did not accept the search as written: {r.get('ERROR') or problems}")
    if int(r["count"]) != len(r["idlist"]):
        raise SystemExit(f"{r['count']} hits but only {len(r['idlist'])} returned; split the search")
    return r["idlist"]


def append(path: Path, fields: list, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", help="name of the search in the config")
    ap.add_argument("--count", action="store_true", help="only count the hits")
    a = ap.parse_args()
    searches = {s["name"]: s for s in yaml.safe_load(CONFIG.read_text(encoding="utf-8"))["search"]}
    if a.name not in searches:
        raise SystemExit(f"no search called {a.name}; there is {', '.join(searches)}")
    s = searches[a.name]
    if s["source"] != "PubMed":
        raise SystemExit(f"source not built yet: {s['source']}")
    query = " ".join(s["query"].split())
    ids = pubmed(query)
    print(f"{len(ids)} hits")
    if a.count:
        return

    got = R.from_pubmed(ids)
    # PubMed also holds books, which come in another format.
    unread = [i for i in ids if i not in got]
    refs, counts, rows, changed = R.load_all(R.REFS), Counter(), [], []
    for i in ids:
        if i in unread:
            rows.append({"pmid": i, "reference": "", "result": "not read"})
            continue
        ref, what = R.add(refs, got[i], f"{s['source']} search: {a.name}", "database", R.today())
        if ref.get("pmid") != i:
            print(f"check: PMID {i} was matched to {ref['id']} by DOI")
        counts[what] += 1
        rows.append({"pmid": i, "reference": ref["id"], "result": what})
        if what != "already there":
            changed.append(ref)
    for ref in changed:  # saved only when all of them could be added
        R.save(ref, R.REFS)
    append(OUT / "searches.csv", ["date", "search", "source", "hits", "new", "found_again", "already_there", "not_read", "query"],
           [{"date": R.today(), "search": a.name, "source": s["source"], "hits": len(ids), "new": counts["new"],
             "found_again": counts["found again"], "already_there": counts["already there"], "not_read": len(unread),
             "query": query}])
    append(OUT / "hits.csv", ["date", "search", "pmid", "reference", "result"],
           [{"date": R.today(), "search": a.name, **r} for r in rows])
    print(", ".join(f"{n} {w}" for w, n in counts.items()))
    if unread:
        print(f"could not be read, not added: {', '.join(unread)}")


if __name__ == "__main__":
    main()
