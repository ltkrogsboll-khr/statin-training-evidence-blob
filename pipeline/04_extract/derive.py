"""Calculate values that follow from the reported ones without assumptions: values.csv -> derived.csv.

    python pipeline/04_extract/derive.py pilots/04_extract-draft

So far: standard deviation from standard error and n. The file is rewritten on every run.
"""
import csv
import math
import sys
from pathlib import Path


def main(folder: Path):
    with open(folder / "values.csv", newline="", encoding="utf-8") as f:
        values = list(csv.DictReader(f))
    out = []
    for r in values:
        if r["spread_type"] == "SE" and r["spread"] and r["n"]:
            sd = float(r["spread"]) * math.sqrt(int(r["n"]))
            out.append(r | {
                "id": f"{r['id']}-sd", "spread": f"{sd:.2g}", "spread_type": "SD", "source": "calculated",
                "location": "", "by": "derive.py", "formula": "SD = SE x sqrt(n)", "from": r["id"],
            })
    with open(folder / "derived.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(values[0]) + ["formula", "from"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} calculated values")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
