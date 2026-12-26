"""The references: one YAML file each in references/, and the bookkeeping around them.

A reference can be added at any time and by any route. It stays in its file and collects results as steps are done.
Everything here is code; models never write to the files.

  python pipeline/references.py add --pmid 23583255 --how "Reference list of Mangone 2024"
  python pipeline/references.py add --doi 10.1000/xyz --how "Tip from a reader"
  python pipeline/references.py add --title "A blog post" --url https://... --how "Found by hand"
  python pipeline/references.py record pmid-23583255 screening direct --by "Lasse" --reason "..."
  python pipeline/references.py types      fetch PubMed's publication types where they are missing
  python pipeline/references.py due        what each reference is waiting for
  python pipeline/references.py check      is every file in the right format?
  python pipeline/references.py flow       redraw docs/prisma-flow.md

The format is described in references/README.md.
"""

import argparse
import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline.lib import describe  # noqa: E402
from pipeline.lib.directness import ELEMENTS, MARKS, TIERS, UNCLEAR  # noqa: E402

REFS = ROOT / "references"
FLOW = ROOT / "docs" / "prisma-flow.md"

# The steps in order, with the outcomes each can have.
STEPS = {
    "screening": (*TIERS, "skipped", "include", "exclude"),  # the last two in older versions
    "fulltext": ("retrieved", "not_retrieved", "skipped"),
    "eligibility": ("include", "out_of_scope", "review"),
}
STOPS = {("screening", "out_of_scope"), ("screening", "exclude"), ("screening", "separate"), ("screening", "no_own_data"),
         ("fulltext", "not_retrieved")}  # nothing is due after these
NEEDS_REASON = {("screening", "out_of_scope"), ("screening", "skipped"), ("fulltext", "skipped"),
                ("eligibility", "out_of_scope")}
KINDS = ("database", "other")
FIELDS = ("id", "pmid", "doi", "url", "title", "authors", "year", "journal", "publication_types", "abstract", "found_by",
          "steps", "study")
TIER_NAMES = {"direct": "Direct", "provisionally_direct": "Provisionally direct", "indirect": "Indirect",
              "separate": "Listed separately", "no_own_data": "No own data", "unresolved": "Unresolved",
              "out_of_scope": "Out of scope"}
INCLUDED = ("direct", "provisionally_direct", "indirect", "include")  # screening outcomes that count as included
NO_DATA_TYPES = {"Comment", "Editorial"}  # PubMed's labels; a letter can have data of its own, so it is not here


def today() -> str:
    return dt.date.today().isoformat()


# ------------------------------------------------------------------ reading and writing files
class _Dumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def _str(dumper, s):
    # Every value is quoted, so YAML never guesses a type; long text is folded into readable lines.
    return dumper.represent_scalar("tag:yaml.org,2002:str", s, style=">" if len(s) > 200 else '"')


def _dict(dumper, d):
    # Field names stay unquoted.
    node = dumper.represent_dict(d.items())
    for k, _ in node.value:
        k.style = None
    return node


_Dumper.add_representer(str, _str)
_Dumper.add_representer(dict, _dict)


def dump(ref: dict) -> str:
    ordered = {k: ref[k] for k in FIELDS if k in ref}
    text = yaml.dump(ordered, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=110)
    if yaml.safe_load(text) != ref:
        raise ValueError(f"{ref.get('id')}: would not read back unchanged")
    return text


def load_all(folder: Path) -> dict:
    refs = {}
    for p in sorted(folder.glob("*.yaml")):
        ref = yaml.safe_load(p.read_text(encoding="utf-8"))
        bad = problems(ref, p.stem)
        if bad:
            raise SystemExit(f"{p.name}: " + "; ".join(bad))
        refs[ref["id"]] = ref
    return refs


def save(ref: dict, folder: Path):
    bad = problems(ref, ref["id"])
    if bad:
        raise SystemExit(f"{ref['id']}: " + "; ".join(bad))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{ref['id']}.yaml").write_text(dump(ref), encoding="utf-8")


# ------------------------------------------------------------------ the format check
def _is_date(s) -> bool:
    try:
        return isinstance(s, str) and dt.date.fromisoformat(s).isoformat() == s
    except ValueError:
        return False


def problems(ref, stem: str) -> list:
    if not isinstance(ref, dict):
        return ["not a set of fields"]
    out = [f"unknown field {k!r}" for k in ref if k not in FIELDS]
    for k in ("id", "title"):
        if not isinstance(ref.get(k), str) or not ref[k].strip():
            out.append(f"{k} is missing or not text")
    if ref.get("id") != stem:
        out.append("id does not match the file name")
    for k in ("pmid", "doi", "url", "year", "journal", "study"):
        if k in ref and (not isinstance(ref[k], str) or not ref[k]):
            out.append(f"{k} must be quoted text; leave it out if unknown")
    if not any(k in ref for k in ("pmid", "doi", "url")):
        out.append("needs a pmid, doi or url")
    if "authors" in ref and not (isinstance(ref["authors"], list) and all(isinstance(a, str) for a in ref["authors"])):
        out.append("authors must be a list of names")
    if "publication_types" in ref and not (isinstance(ref["publication_types"], list)
                                           and all(isinstance(t, str) for t in ref["publication_types"])):
        out.append("publication_types must be a list")
    ab = ref.get("abstract")
    if ab is not None and ab != "none":
        if not isinstance(ab, dict) or set(ab) != {"source", "fetched", "text"} or not _is_date(ab.get("fetched")) \
                or not all(isinstance(ab[k], str) and ab[k] for k in ab):
            out.append('abstract must be "none" or have source, fetched (a date) and text')
    fb = ref.get("found_by")
    if not isinstance(fb, list) or not fb:
        out.append("found_by is missing")
    else:
        for f in fb:
            if not isinstance(f, dict) or set(f) != {"date", "kind", "how"} or not _is_date(f.get("date")) \
                    or f.get("kind") not in KINDS or not isinstance(f.get("how"), str) or not f["how"]:
                out.append("each found_by line needs a date, a kind (database or other) and how")
                break
    steps = ref.get("steps", {})
    if not isinstance(steps, dict):
        return out + ["steps must be a set of fields"]
    for name, s in steps.items():
        if name not in STEPS:
            out.append(f"unknown step {name!r}")
        elif not isinstance(s, dict) or s.get("outcome") not in STEPS[name]:
            out.append(f"{name}: outcome must be one of {', '.join(STEPS[name])}")
        elif not _is_date(s.get("date")) or not s.get("by"):
            out.append(f"{name}: needs a date and by")
        elif (name, s["outcome"]) in NEEDS_REASON and not s.get("reason"):
            out.append(f"{name}: {s['outcome']} needs a reason")
        elif name == "screening" and s["outcome"] != "skipped" and not s.get("text"):
            out.append("screening: needs the fingerprint of the text screened (use the record command)")
        elif "counts" in s and not (isinstance(s["counts"], dict) and all(
                isinstance(c, dict) and all(isinstance(n, int) for n in c.values()) for c in s["counts"].values())):
            out.append(f"{name}: counts must be numbers for each model")
        elif "marks" in s and not (isinstance(s["marks"], dict) and set(s["marks"]) == set(ELEMENTS) and all(
                isinstance(m, dict) and m.get("mark") in (*MARKS, UNCLEAR) and isinstance(m.get("what"), list)
                for m in s["marks"].values())):
            out.append(f"{name}: marks must give a mark and what is behind it for {', '.join(ELEMENTS)}")
    return out


# ------------------------------------------------------------------ what is due
def fingerprint(ref: dict) -> str:
    """Fingerprint of what screening reads: the title and the abstract."""
    ab = ref.get("abstract")
    text = ab["text"] if isinstance(ab, dict) else ""
    return hashlib.sha256(" ".join(f"{ref['title']} {text}".split()).encode()).hexdigest()[:12]


def due(ref: dict, settings: str):
    """The step this reference is waiting for, or None if it is finished. settings is the fingerprint of the current
    screening settings; a decision recorded by hand has none and stands until the text changes."""
    steps = ref.get("steps", {})
    for name in STEPS:
        s = steps.get(name)
        if s is None:
            return name
        if name == "screening" and s["outcome"] != "skipped" and s["text"] != fingerprint(ref):
            return name  # title or abstract changed since it was screened
        if name == "screening" and "settings" in s and s["settings"] != settings:
            return name  # screened with other settings
        if (name, s["outcome"]) in STOPS:
            return None
    return None


# ------------------------------------------------------------------ looking references up
def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "evidence-blob/0.1"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def _clean(s: str) -> str:
    return " ".join(s.split())


def parse_pubmed(xml: bytes) -> dict:
    out = {}
    for art in ET.fromstring(xml).iter("PubmedArticle"):
        def text(path):
            el = art.find(path)
            return _clean("".join(el.itertext())) if el is not None else ""

        pmid = text("MedlineCitation/PMID")
        parts = []
        for ab in art.findall("MedlineCitation/Article/Abstract/AbstractText"):
            t = _clean("".join(ab.itertext()))
            if t:
                parts.append(f"{ab.get('Label')}: {t}" if ab.get("Label") else t)
        authors = []
        for a in art.findall("MedlineCitation/Article/AuthorList/Author"):
            name = a.findtext("CollectiveName") or f"{a.findtext('LastName') or ''} {a.findtext('Initials') or ''}"
            if _clean(name):
                authors.append(_clean(name))
        doi = next((_clean(e.text) for e in art.findall("PubmedData/ArticleIdList/ArticleId")
                    if e.get("IdType") == "doi" and e.text), "")
        date = "MedlineCitation/Article/Journal/JournalIssue/PubDate/"
        ref = {"id": f"pmid-{pmid}", "pmid": pmid, "doi": doi.lower(), "title": text("MedlineCitation/Article/ArticleTitle"),
               "authors": authors, "year": text(date + "Year") or text(date + "MedlineDate")[:4],
               "journal": text("MedlineCitation/Article/Journal/ISOAbbreviation"),
               "publication_types": [_clean(t.text) for t in art.iter("PublicationType") if t.text]}
        ref = {k: v for k, v in ref.items() if v}
        ref["abstract"] = {"source": "PubMed", "fetched": today(), "text": "\n".join(parts)} if parts else "none"
        out[pmid] = ref
    return out


def from_pubmed(pmids: list) -> dict:
    out = {}
    for i in range(0, len(pmids), 100):
        q = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids[i:i + 100]), "retmode": "xml"})
        out.update(parse_pubmed(_get(f"{EUTILS}efetch.fcgi?{q}")))
        time.sleep(0.4)
    return out


def from_doi(doi: str):
    """PubMed's version if it has the paper, otherwise the publisher's (Crossref)."""
    q = urllib.parse.urlencode({"db": "pubmed", "term": f'"{doi}"[aid]', "retmode": "json"})
    ids = json.loads(_get(f"{EUTILS}esearch.fcgi?{q}"))["esearchresult"].get("idlist", [])
    time.sleep(0.4)
    if len(ids) == 1:
        ref = from_pubmed(ids).get(ids[0])
        if ref and ref.get("doi") == doi:
            return ref
    try:
        m = json.loads(_get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")))["message"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    if not m.get("title"):
        return None

    def plain(s):
        return _clean(html.unescape(re.sub(r"<[^>]+>", " ", s)))

    year = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
    ref = {"id": slug("doi", doi), "doi": doi, "title": plain(m["title"][0]),
           "authors": [_clean(f"{a.get('family') or a.get('name', '')} {a.get('given', '')}") for a in m.get("author", [])],
           "year": str(year) if year else "", "journal": (m.get("container-title") or [""])[0]}
    ref = {k: v for k, v in ref.items() if v}
    if m.get("abstract"):
        ref["abstract"] = {"source": "Crossref", "fetched": today(), "text": re.sub(r"^Abstract[:.]?\s+", "", plain(m["abstract"]))}
    # No abstract in Crossref doesn't mean the paper has none, so the field is left out: not found yet.
    return ref


def slug(prefix: str, s: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return f"{prefix}-{base[:60].strip('-')}-{hashlib.sha256(s.encode()).hexdigest()[:6]}"


def norm_doi(s: str) -> str:
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s.strip(), flags=re.I).lower()


# ------------------------------------------------------------------ adding
def add(refs: dict, new: dict, how: str, kind: str, date: str) -> tuple:
    """Add a reference, or a found_by line if we already have it. Returns (reference, what happened)."""
    line = {"date": date, "kind": kind, "how": how}
    same = [r for r in refs.values() if any(new.get(k) and new[k] == r.get(k) for k in ("pmid", "doi", "url"))]
    if len(same) > 1:
        raise SystemExit(f"{new['id']} matches more than one file: {', '.join(r['id'] for r in same)}")
    if same:
        ref = same[0]
        if any(f["how"] == how for f in ref["found_by"]):
            return ref, "already there"
        ref["found_by"].append(line)
        return ref, "found again"
    ref = dict(new, found_by=[line])
    refs[ref["id"]] = ref
    return ref, "new"


def cmd_add(a, folder):
    given = [bool(a.pmid), bool(a.doi), bool(a.title)]
    if sum(given) != 1:
        raise SystemExit("give one of --pmid, --doi or --title (with --url)")
    if not _is_date(a.date):
        raise SystemExit("--date must look like 2026-12-22")
    refs, found = load_all(folder), []
    if a.pmid:
        pmids = list(dict.fromkeys(a.pmid))
        if not all(p.isdigit() for p in pmids):
            raise SystemExit("a PMID is a number")
        got = from_pubmed(pmids)
        missing = [p for p in pmids if p not in got]
        if missing:
            raise SystemExit(f"not in PubMed, nothing added: {', '.join(missing)}")
        found = [got[p] for p in pmids]
    elif a.doi:
        ref = from_doi(norm_doi(a.doi))
        if ref is None:
            raise SystemExit(f"DOI not found, nothing added: {a.doi}")
        found = [ref]
    else:
        if not a.url:
            raise SystemExit("a reference added by title needs --url")
        found = [{"id": slug("url", a.url), "url": a.url, "title": _clean(a.title)}]
        if a.year:
            found[0]["year"] = a.year
        if a.no_abstract:
            found[0]["abstract"] = "none"
    counts = Counter()
    for new in found:
        ref, what = add(refs, new, a.how, a.kind, a.date)
        if what != "already there":
            save(ref, folder)
        counts[what] += 1
        print(f"{what}: {ref['id']}  {ref['title'][:80]}")
    print(", ".join(f"{n} {w}" for w, n in counts.items()))


def cmd_types(a, folder):
    refs = load_all(folder)
    want = [r for r in refs.values() if "pmid" in r and "publication_types" not in r]
    got = from_pubmed([r["pmid"] for r in want])
    for r in want:
        types = got.get(r["pmid"], {}).get("publication_types")
        if types:
            save({**r, "publication_types": types}, folder)
    print(f"publication types added to {sum('publication_types' in got.get(r['pmid'], {}) for r in want)} of {len(want)}")


def cmd_record(a, folder):
    if (a.step, a.outcome) == ("screening", "include"):
        raise SystemExit(f"screening has tiers now: {', '.join(TIERS)}, or skipped")
    refs = load_all(folder)
    if a.id not in refs:
        raise SystemExit(f"no such reference: {a.id}")
    ref = refs[a.id]
    before = list(STEPS)[:list(STEPS).index(a.step)]
    steps = ref.setdefault("steps", {})
    for b in before:
        if b not in steps:
            raise SystemExit(f"{b} has not been done. Record it first, or record it as skipped with a reason.")
    waiting = due(ref, describe.current_settings())
    if waiting in before:
        raise SystemExit(f"{waiting} is due again because the text or the settings changed.")
    if any((b, steps[b]["outcome"]) in STOPS for b in before):
        raise SystemExit(f"{a.id} stopped at an earlier step.")
    s = {"outcome": a.outcome, "date": today(), "by": a.by}
    if a.reason:
        s["reason"] = a.reason
    if a.step == "screening" and a.outcome != "skipped":
        s["text"] = fingerprint(ref)
    steps[a.step] = s
    if a.step == "fulltext":
        steps.pop("eligibility", None)  # decided on another text, so it is due again
    ref["steps"] = {k: steps[k] for k in STEPS if k in steps}
    if a.study:
        ref["study"] = a.study
    save(ref, folder)
    print(f"{a.id}: {a.step} = {a.outcome}")


def cmd_due(a, folder):
    refs, settings = load_all(folder), describe.current_settings()
    for step in STEPS:
        ids = [r for r in refs.values() if due(r, settings) == step]
        print(f"{step}: {len(ids)} waiting")
        if a.list:
            for r in ids:
                print(f"  {r['id']}  {r['title'][:80]}")
    no_abs = sum(1 for r in refs.values() if "abstract" not in r)
    print(f"finished: {sum(1 for r in refs.values() if due(r, settings) is None)}")
    print(f"abstract not found yet: {no_abs}")


def cmd_check(a, folder):
    bad, seen = 0, {}
    files = sorted(folder.glob("*.yaml"))
    for p in files:
        try:
            ref = yaml.safe_load(p.read_text(encoding="utf-8"))
            issues = problems(ref, p.stem)
        except yaml.YAMLError as e:
            ref, issues = {}, [f"not valid YAML: {e}"]
        if isinstance(ref, dict):
            for k in ("pmid", "doi", "url"):
                if isinstance(ref.get(k), str):
                    other = seen.setdefault((k, ref[k]), p.name)
                    if other != p.name:
                        issues.append(f"same {k} as {other}")
        for i in issues:
            print(f"{p.name}: {i}")
        bad += bool(issues)
    print(f"{len(files)} files, {bad} with problems")
    sys.exit(1 if bad else 0)


# ------------------------------------------------------------------ the flow diagram
def standing(ref: dict, settings: str) -> tuple:
    """Where a reference stands now, and what that rests on: (included, separate, unresolved, out_of_scope, review or
    waiting; abstract or full text). Screening counts until eligibility has been decided."""
    steps = ref.get("steps", {})
    if due(ref, settings) == "screening":
        return "waiting", None
    if "eligibility" in steps:
        basis = "full text" if steps["fulltext"]["outcome"] == "retrieved" else "abstract"
        return {"include": "included", "out_of_scope": "out_of_scope", "review": "review"}[steps["eligibility"]["outcome"]], basis
    o = steps["screening"]["outcome"]
    return ("included" if o in INCLUDED else
            {"out_of_scope": "out_of_scope", "exclude": "out_of_scope", "separate": "separate",
             "no_own_data": "review"}.get(o, "unresolved")), "abstract"


def count(refs: dict) -> tuple:
    c = Counter()
    reasons, studies = Counter(), set()
    settings = describe.current_settings()
    for r in refs.values():
        c["total"] += 1
        c["first_" + r["found_by"][0]["kind"]] += 1
        for f in r["found_by"][1:]:
            c["again_" + f["kind"]] += 1
        status, basis = standing(r, settings)
        if status == "included":
            c["included"] += 1
            c["included on " + basis] += 1
            studies.add(r.get("study") or r["id"])
        waiting = due(r, settings)
        steps = r.get("steps", {})
        for name in STEPS:
            if waiting == name:
                c[name + "_waiting"] += 1
                break
            outcome = steps[name]["outcome"]
            c[f"{name}_{outcome}"] += 1
            if (name, outcome) == ("eligibility", "out_of_scope"):
                reasons[steps[name]["reason"]] += 1
            if (name, outcome) in STOPS:
                break
        if status == "unresolved":
            c["unresolved"] += 1
    return dict(c), reasons, len(studies)


def flow_markdown(refs: dict) -> str:
    counts, reasons, n_studies = count(refs)

    def n(k):
        return counts.get(k, 0)

    included = [f"{TIER_NAMES[t].lower()}: {n(f'screening_{t}')}" for t in INCLUDED if t in TIER_NAMES]
    sent_on = sum(n(f"screening_{t}") for t in (*INCLUDED, "unresolved", "skipped"))
    assessed = sum(n(f"eligibility_{o}") for o in STEPS["eligibility"])
    why = "".join(f"<br/>{html.escape(r).replace('#', '&#35;')}: {k}" for r, k in reasons.most_common())
    return f"""# PRISMA flow as of {today()}

Drawn by `python pipeline/references.py flow` from the files in [`references/`](../references/). Don't edit by hand.

```mermaid
flowchart TB
  DB["<b>Databases and registers</b><br/>first found here: {n('first_database')}<br/>found again: {n('again_database')}"]
  OT["<b>Other sources</b><br/>first found here: {n('first_other')}<br/>found again: {n('again_other')}"]
  ALL["<b>References</b><br/>{n('total')}"]
  SW["Awaiting screening<br/>{n('screening_waiting')}"]
  SX["Out of scope<br/>(excluded at screening)<br/>{n('screening_out_of_scope')}"]
  SS["Listed separately: the groups<br/>differ in more than the exposure<br/>{n('screening_separate')}"]
  SR["No own data, used for<br/>finding missed studies<br/>{n('screening_no_own_data')}"]
  ON["<b>Sent on</b><br/>{sent_on}<br/>{'<br/>'.join(included)}<br/>unresolved: {n('screening_unresolved')}<br/>skipped screening: {n('screening_skipped')}"]
  AB["<b>On the abstract for now</b><br/>{sent_on - assessed}<br/>awaiting full text: {n('fulltext_waiting')}<br/>full text not retrieved: {n('fulltext_not_retrieved')}<br/>awaiting eligibility: {n('eligibility_waiting')}"]
  EL["<b>Assessed for eligibility</b><br/>{assessed}"]
  UN["Unresolved<br/>{n('unresolved')}"]
  EX["Out of scope<br/>(excluded at eligibility)<br/>{n('eligibility_out_of_scope')}{why}"]
  RV["Found to have no own data<br/>{n('eligibility_review')}"]
  IN["<b>Included</b><br/>studies: {n_studies}<br/>reports: {n('included')}<br/>on the abstract: {n('included on abstract')}<br/>on the full text: {n('included on full text')}"]

  DB --> ALL
  OT --> ALL
  ALL --> SW
  ALL --> SX
  ALL --> SS
  ALL --> SR
  ALL --> ON
  ON --> AB
  ON --> EL
  AB --> UN
  AB --> IN
  EL --> IN
  EL --> EX
  EL --> RV
```

## Reading it
- Each reference is counted once, where it was first found. "Found again" is what PRISMA calls duplicates.
- "Awaiting" is work not done yet.
- "Out of scope" is what PRISMA calls excluded. The references stay here with their descriptions and the reason, and can
  come back if [what counts](../config/claim.yaml) is changed.
- Direct, provisionally direct and indirect are [defined here](../RULES.md). All three count as included on the abstract
  until the full text has been assessed. Direct does not mean good evidence.
- Several reports can be one study. Reports not yet linked to a study count as one each.
"""


def cmd_flow(a, folder):
    out = Path(a.out)
    out.write_text(flow_markdown(load_all(folder)), encoding="utf-8")
    print(f"wrote {out}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refs", type=Path, default=REFS, help="folder with the reference files")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("--pmid", nargs="+")
    p.add_argument("--doi")
    p.add_argument("--title")
    p.add_argument("--url")
    p.add_argument("--year")
    p.add_argument("--no-abstract", action="store_true", help="with --title: it has no abstract")
    p.add_argument("--how", required=True, help="how it was found")
    p.add_argument("--kind", choices=KINDS, default="other")
    p.add_argument("--date", default=today(), help="when it was found")
    p.set_defaults(run=cmd_add)
    p = sub.add_parser("record")
    p.add_argument("id")
    p.add_argument("step", choices=list(STEPS))
    p.add_argument("outcome")
    p.add_argument("--by", required=True, help="who or what decided")
    p.add_argument("--reason")
    p.add_argument("--study", help="name shared by all reports of one study")
    p.set_defaults(run=cmd_record)
    p = sub.add_parser("due")
    p.add_argument("--list", action="store_true")
    p.set_defaults(run=cmd_due)
    sub.add_parser("types").set_defaults(run=cmd_types)
    sub.add_parser("check").set_defaults(run=cmd_check)
    p = sub.add_parser("flow")
    p.add_argument("--out", default=str(FLOW))
    p.set_defaults(run=cmd_flow)
    a = ap.parse_args(argv)
    a.run(a, a.refs)


if __name__ == "__main__":
    main()
