"""The status at the top of README.md, written between its two status comments from the files in the repository. Calls no
model.

    python pipeline/status.py        (or pipeline/update.py, which also redraws the tables and figures)

It says how far each step has come and what kinds of studies there are, not what they found (AGENTS.md).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import overview, reading_depth, references  # noqa: E402

README = ROOT / "README.md"
START, END = "<!-- status: written by pipeline/update.py, don't edit by hand -->", "<!-- end of status -->"
# what each result of the sorting means for this claim, in the words of RULES.md
MEANING = {
    "direct": "People, all of them training, on a statin or not, with cardiorespiratory fitness measured",
    "provisionally_direct": "The same, but the abstract names no outcome in scope or leaves something unclear",
    "indirect": "Differs on at least one point: animals or cells, no training, another comparison or another outcome",
    "separate": "The groups differ in more than the statin"}


def anchor(tier: str) -> str:
    """The end of a link to the part of docs/overview/papers.md about a category; its heading has no number, so that the link lasts."""
    return references.TIER_NAMES[tier].lower().replace(" ", "-")


def started(stage: str) -> bool:
    """Whether a stage has any output."""
    return any(not p.name.startswith(".") for p in (ROOT / "data" / stage).iterdir())


def analyses() -> int:
    """How many analyses of the data there are, by the author or anyone else (analyses/README.md)."""
    return len(list((ROOT / "analyses").glob("*/analysis.yaml")))


def answer() -> str:
    """Whether there is an answer yet, also for the website's description in search results."""
    return "" if analyses() else "There is no answer to the claim yet. "


def basis(d: overview.Data) -> str:
    n = len(d.full)
    return (f"The tables and figures rest on the abstracts. {n} paper{'s have' if n > 1 else ' has'} also been "
            "[read in full](docs/overview/reading-depth.md)." if n else d.basis())


def last_change(refs: dict, calls: list[dict], corrections: list[dict]) -> str:
    """The date of the latest work on the data, so that redrawing alone changes nothing."""
    return max([f["date"] for r in refs.values() for f in r["found_by"]]
               + [s["date"] for r in refs.values() for s in r.get("steps", {}).values()]
               + [c["created"][:10] for c in calls] + [c["date"] for c in corrections])


def block() -> str:
    d = overview.Data()
    counts, _, _ = references.count(d.refs)
    included = {i for i, s in d.status.items() if s == "included"}
    short = d.short & included - set(d.rows)
    detailed = included & set(d.rows)
    calls = [c for f in ("calls.csv", "calls_short.csv") for c in overview.read(overview.VALUES.with_name(f))]
    searches = len(overview.read(ROOT / "data" / "01_search" / "searches.csv"))
    n = lambda k: counts.get(k, 0)  # noqa: E731
    waiting = n("screening_waiting")
    depth = [p for rows in reading_depth.papers(d).values() for p in rows]
    steps = [
        ["[Search](pipeline/01_search/README.md)", f"{n('total')} references: {n('first_database')} from {searches} database "
         f"search{'es' * (searches != 1)}, {n('first_other')} from other sources"],
        ["[Sorting](data/02_sort/summary.md)", f"{n('total') - waiting} done on title and abstract, {waiting} "
         f"waiting; {len(included)} papers included ([flow diagram](docs/prisma-flow.md))"],
        ["[Extraction](pipeline/04_extract/README.md)", f"{len(detailed) + len(short)} of the {len(included)} included papers: "
         f"{len(detailed)} in detail, {len(short)} in short form"],
        ["[Full texts](docs/overview/reading-depth.md)", f"{sum(p['pdf'] for p in depth)} PDFs; values extracted from "
         f"{reading_depth.full_text_count(depth)}"],
        ["Risk of bias", "[started](data/05_risk_of_bias/)" if started("05_risk_of_bias") else "not started"],
        ["[Analyses](analyses/README.md)", str(analyses() or "none yet")]]
    tiers = {t: sum(len(ids) for tier, *_, ids in overview.grouped(d) if tier == t) for t in MEANING}
    date = max([last_change(d.refs, calls, [c for cs in d.corrections.values() for c in cs])]
               + [r["date"] for r in reading_depth.read(reading_depth.RETRIEVED)])
    return "\n".join([
        f"**Status, {date}.** {answer()}{basis(d)}", "",
        *overview.table(["Step", "Status"], steps), "",
        "## What evidence there is", "",
        *overview.table(["", "Papers", "What they are"],
                        [[f"[{references.TIER_NAMES[t]}](docs/overview/papers.md#{anchor(t)})", str(tiers[t]), MEANING[t]] for t in MEANING]), "",
        "Sorted by code from what models read in the abstracts ([the rules](RULES.md)). A paper is sorted by its comparison closest "
        "to the claim, so it can also have groups that didn't train. Direct does not mean good evidence.", "",
        "[![What the papers studied](docs/overview/combinations.svg)](docs/overview/combinations.md)", "",
        "## How deeply it has been read", "",
        "[![One square per paper, by how deeply it has been read](docs/overview/reading-depth.svg)](docs/overview/reading-depth.md)"])


def main():
    text = README.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise SystemExit("README.md must hold the two status comments once each, in order")
    before, after = text.split(START)[0], text.split(END)[1]
    README.write_text(f"{before}{START}\n{block()}\n{END}{after}", encoding="utf-8")
    print("wrote the status in README.md")


if __name__ == "__main__":
    main()
