"""Build the pilot input: the pre-protocol scoping collection as screening records.

Pilot only. The scoping collection is not the review's search; this file exists to
test the screening machinery on records whose content is known.

Sources:
  - the 40 records in the evidence library (title and abstract from each record file)
  - the 16 records excluded at scoping that have a PMID (title and abstract from PubMed)
The 10 excluded at scoping without a PMID are left out.

Usage:
  python pipeline/pilot/build_records.py --library <path to library/records> --out data/pilot/records.csv
"""

import argparse
import csv
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

# Excluded at scoping (library/collections/statins-vo2max.md, "Excluded after screening"), those with a PMID.
EXCLUDED_AT_SCOPING_PMIDS = [
    "2006566", "9322808", "16224050", "23958263", "42347439", "23306418", "21458815", "22829944",
    "10368879", "22661624", "17410478", "8497434", "9088584", "22018642", "26197031", "26059690",
]

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


def read_library_record(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    front, body = text.split("\n---\n", 1) if text.startswith("---") else ("", text)
    meta = {}
    for line in front.splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    abstract = ""
    m = re.search(r"^## Abstract\s*\n(.*?)(?=^## |\Z)", body, flags=re.S | re.M)
    if m:
        abstract = m.group(1).strip()
        abstract = re.sub(r"\*\*(.+?)\*\*", r"\1", abstract)  # drop markdown bold
        abstract = re.sub(r"\n{2,}", "\n", abstract)
    return {
        "record_id": f"pmid-{meta['pmid']}" if meta.get("pmid") else meta["id"],
        "pmid": meta.get("pmid", ""),
        "title": meta.get("title", ""),
        "abstract": abstract,
        "pilot_group": "scoping-kept",
    }


def fetch_pubmed(pmids: list[str]) -> list[dict]:
    query = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids), "retmode": "xml",
                                    "tool": "statin-training-review"})
    with urllib.request.urlopen(f"{EUTILS}?{query}", timeout=60) as r:
        root = ET.fromstring(r.read())
    out = []
    for art in root.iter("PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID", "")
        title = "".join(art.find(".//ArticleTitle").itertext()).strip() if art.find(".//ArticleTitle") is not None else ""
        parts = []
        for ab in art.iter("AbstractText"):
            label = ab.get("Label")
            txt = "".join(ab.itertext()).strip()
            parts.append(f"{label}: {txt}" if label else txt)
        out.append({"record_id": f"pmid-{pmid}", "pmid": pmid, "title": title,
                    "abstract": "\n".join(parts), "pilot_group": "scoping-excluded"})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()

    rows = [read_library_record(p) for p in sorted(a.library.glob("*.md"))]
    time.sleep(0.4)
    fetched = fetch_pubmed(EXCLUDED_AT_SCOPING_PMIDS)
    missing = set(EXCLUDED_AT_SCOPING_PMIDS) - {r["pmid"] for r in fetched}
    rows += fetched

    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["record_id", "pmid", "title", "abstract", "pilot_group"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} records written to {a.out}")
    print(f"  no abstract: {sum(1 for r in rows if not r['abstract'])}")
    if missing:
        print(f"  PMIDs not returned by PubMed: {sorted(missing)}")


if __name__ == "__main__":
    main()
