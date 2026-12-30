"""Sort the references again if a mark, a rule or a correction has changed, and update the tables and figures, from the files in the
repository. Calls no model and costs nothing.

    python pipeline/update.py

Sorts by RULES.md and config/claim.yaml, writes data/02_sort/, redraws docs/overview/ and
docs/prisma-flow.md, writes the status in README.md, then lists what needs attention: references waiting for a step that
calls a model, and outcome names nobody has looked at. The figure of what a run added (run_figure.py) belongs to that
run and is not redrawn.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "pipeline" / "02_sort")]
import sort  # noqa: E402
import summarise  # noqa: E402
from pipeline import overview, paper_list, reading_depth, references, status  # noqa: E402
from pipeline.lib import describe, extraction  # noqa: E402


def waiting() -> list[str]:
    refs, settings = references.load_all(references.REFS), describe.current_settings()
    extracted = {r["reference"] for r in overview.read(overview.VALUES)}
    select = extraction.selection()
    screen, extract, other = [], [], []
    for i, r in refs.items():
        stands, _ = references.standing(r, settings)
        for c in r.get("steps", {}).get("screening", {}).get("corrected", []):
            if "models_now" in c:
                other.append(f"{i}: the correction of {c['question']} was made when the models said {c['models_said']!r}; now they "
                             f"say {c['models_now']!r}. Look at it again, then change models_said or remove the row")
        if stands == "waiting":
            screen.append(i + ("" if "abstract" in r else " (no abstract found yet)"))
        elif extraction.selected(r, select) and i not in extracted and isinstance(r.get("abstract"), dict):
            extract.append(i)
    return [f"{len(ids)} waiting for {step}: {', '.join(ids)}"
            for step, ids in (("sorting", screen), ("extraction", extract)) if ids] + other


def main():
    sort.main()
    summarise.main()
    notes = overview.main()
    paper_list.main()
    reading_depth.main()
    references.main(["flow"])
    status.main()
    notes += waiting()
    print("\nNeeds attention:" if notes else "\nNothing needs attention.")
    for n in notes:
        print(f"- {n}")


if __name__ == "__main__":
    main()
