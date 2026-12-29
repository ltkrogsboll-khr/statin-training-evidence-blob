"""Have a model write right answers for the pilot of extraction from full texts, before any extraction is made.

    python pipeline/06_extract/write_right_answers.py --config config/pilot-06_extract-fulltext.yaml [--yes]

One call per paper to the model under `right_answers_by`, which is none of those being compared. It doesn't see the other list.
Without --yes it shows the cost and sends nothing. Writes the list named after the model under `right_answers`.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
from extract_full_text import ANSWER_COLUMNS, Run, Stop, write  # noqa: E402
from pipeline.lib import extraction as x  # noqa: E402
from pipeline.lib import full_text as ft  # noqa: E402
from pipeline.lib import llm  # noqa: E402

EST_OUTPUT = 10000


def schema() -> dict:
    return ft._obj({"answers": ft._list(ft._obj({**{c: ft.TEXT for c in ANSWER_COLUMNS[2:]}, "expect": ft._one_of(["row", "no row"]),
                                                 "spread_type": ft._one_of(["", *x.SPREAD_TYPES])}))})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--yes", action="store_true", help="send what is not cached")
    a = ap.parse_args()
    run = Run(ft.settings(a.config), a.yes)
    ex, model = run.ex, run.ex["right_answers_by"]
    message = (f"The definitions of the format:\n\n{run.defs['text']}\n\nThe instructions the extractors get:\n\n{ft.prompt(ex['prompt'], ex)}"
               "\n\n---\n\nNow write the list of difficult places in the attached paper.")
    jobs = {ref: run.job(model, ft.prompt(ex["right_answers_prompt"], ex), message, schema(), ref, 40000, 1, {"step": "right answers"})
            for ref in run.pdf}
    try:
        run.ask("Right answers", list(jobs.values()), EST_OUTPUT)
    except Stop as e:
        print(e)
        return
    out = []
    for ref, j in jobs.items():
        for i, r in enumerate((run.answer(j) or {}).get("answers", []), 1):
            row = ft.without_quotes({**r, "id": f"{ref}-r{i:02d}", "reference": ref}, run.text[ref])
            row["field"] = re.sub(r"\s*\|\s*", "|", row["field"].replace("`", ""))
            out.append(row)
    path = ROOT / ex["right_answers"][model["id"]]
    write(path, ANSWER_COLUMNS, out)
    llm.write_log(run.cache, list(jobs.values()), path.with_name(path.stem + "_calls.csv"))
    cost = sum(llm.actual_cost(run.cache.get(j["key"])) for j in jobs.values())
    print(f"{len(out)} right answers in {path.relative_to(ROOT)}. Cost ${cost:.2f}.")


if __name__ == "__main__":
    main()
