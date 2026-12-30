"""Tests of the screening rules and scripts with made-up answers. They call no model and change no file in the repository.

    python -m unittest discover tests
"""

import copy
import csv
import json
import re
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "pipeline" / "02_sort")]
import screen  # noqa: E402
import sort as sort_step  # noqa: E402
import summarise  # noqa: E402
from pipeline import overview, references, run_figure  # noqa: E402
from pipeline.lib import corrections, describe, directness, extraction, llm, screening  # noqa: E402

CLAIM = describe.load_claim()
FITNESS = ("cardiorespiratory fitness", "whole body")


def comparison(population="people", condition="all", comparison="no statin", differ="no"):
    return {"groups": "", "population": population, "condition": condition, "comparison": comparison, "differ": differ,
            "strength_training": "no", **{f"{q}_quote": "" for q in ("population", "condition", "comparison", "differ")}}


def answer(*comparisons, outcomes=(FITNESS,), paper="own data", exposed="yes"):
    return {"paper": paper, "paper_quote": "", "exposed": exposed, "exposed_quote": "", "disease": "",
            "comparisons": list(comparisons), "outcomes": [{"name": o, "outcome": o, "tissue": t, "quote": ""} for o, t in outcomes]}


def sort(*models, title_only=False):
    """The result for one list of answers per model."""
    return directness.combine({f"m{i}": [directness.reading(a, CLAIM) for a in answers] for i, answers in enumerate(models)},
                              title_only)


def tier(*args, **kw):
    a = answer(*args, **kw)
    return sort([a] * 3, [a] * 3)["tier"]


class Rules(unittest.TestCase):
    def test_tiers(self):
        muscle, liver, heart = (("energy metabolism", t) for t in ("skeletal muscle", "liver", "heart"))
        lipids = ("blood lipids", "blood")
        for want, got in [
            ("direct", tier(comparison())),
            ("indirect", tier(comparison(condition="none"))),
            ("indirect", tier(comparison(condition="some"))),
            ("indirect", tier(comparison(comparison="before and after"))),
            ("indirect", tier(comparison("animals"), outcomes=[("exercise capacity", "whole body")])),
            ("indirect", tier(comparison("animals", "none"), outcomes=[muscle])),
            ("indirect", tier(comparison("skeletal muscle cells", "none"), outcomes=[muscle])),
            ("out_of_scope", tier(comparison("animals", "none"), outcomes=[liver])),
            ("indirect", tier(comparison("animals", "none"), outcomes=[liver, heart])),
            ("indirect", tier(comparison(condition="none"), outcomes=[("energy metabolism", "whole body during exercise")])),
            ("out_of_scope", tier(comparison(condition="none"), outcomes=[("energy metabolism", "whole body")])),
            ("out_of_scope", tier(comparison("other cells", "none"), outcomes=[muscle])),
            ("out_of_scope", tier(comparison(comparison="no statin comparison"))),
            ("out_of_scope", tier(exposed="no")),
            ("no_own_data", tier(paper="review")),
            ("out_of_scope", tier(paper="review", exposed="no")),
            # only the outcome is missing or out of scope
            ("provisionally_direct", tier(comparison(), outcomes=[])),
            ("provisionally_direct", tier(comparison(), outcomes=[lipids])),
            ("out_of_scope", tier(comparison(condition="none"), outcomes=[lipids])),
            ("indirect", tier(comparison(condition="none"), outcomes=[])),
            # the groups differ in more than the exposure
            ("separate", tier(comparison(condition="some", differ="yes"))),
            ("out_of_scope", tier(comparison(differ="yes"), outcomes=[lipids])),
            ("direct", tier(comparison(differ="unclear"))),
            # something else is unclear
            ("provisionally_direct", tier(comparison(condition="unclear"))),
            ("provisionally_direct", tier()),
            ("indirect", tier(comparison("animals", "unclear"))),
        ]:
            self.assertEqual(got, want)

    def test_the_closest_comparison_decides(self):
        self.assertEqual(tier(comparison(condition="none"), comparison()), "direct")
        self.assertEqual(tier(comparison(differ="yes"), comparison(condition="none")), "indirect")

    def test_disagreement_never_puts_out_of_scope(self):
        good, off = answer(comparison()), answer(comparison("other cells", "none"), outcomes=[("other", "other")])
        for bad in (off, answer(exposed="no"), answer(paper="review"), answer(comparison(differ="yes"))):
            self.assertEqual(sort([good] * 3, [bad] * 3)["tier"], "direct")
        unclear = answer(comparison(*["unclear"] * 3), outcomes=[])
        self.assertNotEqual(sort([unclear] * 3, [off] * 3)["tier"], "out_of_scope")
        self.assertEqual(sort([good, good, off], [good] * 3)["tier"], "direct")

    def test_what_the_models_differ_on_is_recorded(self):
        r = sort([answer(comparison())] * 3, [answer(comparison(condition="none"))] * 3)
        self.assertEqual((r["models_differ"], r["marks"]["condition"]), (["condition"], {"mark": "target", "what": ["all"]}))

    def test_three_different_answers_are_unclear(self):
        self.assertEqual(directness.majority(["target", "accepted", "off"]), "unclear")

    def test_a_title_is_out_of_scope_only_on_exposure_or_population(self):
        def title(*a, **kw):
            return sort([answer(*a, **kw)] * 3, [answer(*a, **kw)] * 3, title_only=True)["tier"]
        self.assertEqual(title(comparison()), "unresolved")
        self.assertEqual(title(comparison(comparison="no statin comparison"), outcomes=[("other", "blood")]), "unresolved")
        self.assertEqual(title(comparison("other cells")), "out_of_scope")
        self.assertEqual(title(exposed="no"), "out_of_scope")

    def test_every_result_has_a_reason(self):
        for marks in ({"population": "off"}, {"condition": "accepted"}, {"outcome": "off"}, {}):
            m = {e: {"mark": marks.get(e, "target"), "what": []} for e in directness.ELEMENTS}
            t = directness.tier({e: x["mark"] for e, x in m.items()})
            self.assertTrue(directness.reason({"tier": t, "marks": m, "exposed": "yes"}))


def correction(question="condition", said="all", correct="none", **kw):
    return {"reference": "pmid-1", "question": question, "models_said": said, "correct": correct, "reason": "r",
            "location": "abstract", "by": "someone", "date": "2026-12-27", **kw}


class Corrections(unittest.TestCase):
    def applied(self, *rows, models=None):
        result = sort(*(models or [[answer(comparison())] * 3] * 2))
        return result, corrections.apply(result, [{k: v for k, v in r.items() if k != "reference"} for r in rows], CLAIM)

    def test_the_rules_sort_again_from_the_corrected_answer(self):
        for want, row in [("indirect", correction()),
                          ("indirect", correction("outcome", FITNESS[0], "energy metabolism (skeletal muscle); blood lipids")),
                          ("provisionally_direct", correction("outcome", FITNESS[0], "blood lipids")),
                          ("provisionally_direct", correction(correct="unclear")),
                          ("separate", correction("differ", "no", "yes")),
                          ("no_own_data", correction("own_data", "yes", "no")),
                          ("out_of_scope", correction("exposed", "yes", "no"))]:
            self.assertEqual(corrections.problem(row, CLAIM), "", row)
            self.assertEqual(self.applied(row)[1]["tier"], want, row)

    def test_the_models_answers_are_kept(self):
        before, after = self.applied(correction())
        self.assertEqual((before["tier"], before["marks"]["condition"]["what"]), ("direct", ["all"]))
        self.assertEqual((after["answers"], after["models_differ"]), (before["answers"], before["models_differ"]))
        self.assertNotIn("models_now", after["corrected"][0])

    def test_a_correction_is_flagged_when_the_models_answer_something_else(self):
        _, after = self.applied(correction(), models=[[answer(comparison(condition="some"))] * 3] * 2)
        self.assertEqual((after["tier"], after["corrected"][0]["models_now"]), ("indirect", "some"))

    def test_a_row_that_cannot_be_used_stops(self):
        for bad in (correction(correct="maybe"), correction("tier", "direct", "indirect"), correction(reason=""),
                    correction("differ", "no", "all"), correction(date="27/12"), correction(correct="all; none"),
                    correction("outcome", FITNESS[0], "energy metabolism"), correction("outcome", "x", "energy metabolism (tail)")):
            self.assertTrue(corrections.problem(bad, CLAIM), bad)

    def test_the_file_in_the_repository_can_be_used(self):
        refs = references.load_all(references.REFS)
        rows = corrections.load(ROOT / "data" / "02_sort" / "corrections.csv", CLAIM, refs)
        for i, mine in rows.items():
            self.assertTrue(corrections.current(refs[i]["steps"]["screening"], mine), f"{i}: run pipeline/update.py")


class Question(unittest.TestCase):
    def test_the_screeners_see_neither_the_claim_nor_the_marks(self):
        text = describe.user_message(CLAIM, {"title": "", "abstract": ""}) + json.dumps(describe.schema(CLAIM))
        for hidden in ("blunt", "out of scope", "substitute", "accepted", "indirect", "include"):
            self.assertNotIn(hidden, text)
        for e in directness.ELEMENTS:
            for c in CLAIM[e]["categories"].values():
                self.assertNotIn(c.get("why", "\0"), text)

    def test_the_rules_do_not_mention_the_claim(self):
        for f in ("RULES.md", "pipeline/lib/directness.py"):
            self.assertIsNone(re.search("statin(?!-training)|aerobic|VO2|fitness", (ROOT / f).read_text(), re.I), f)

    def test_a_changed_mark_changes_the_fingerprint_but_not_the_question(self):
        cfg = yaml.safe_load(describe.DEFAULT_CONFIG.read_text())
        changed = copy.deepcopy(CLAIM)
        changed["outcome"]["categories"]["blood lipids"]["mark"] = "accepted"
        with mock.patch.object(describe, "load_prompts", return_value=[]):
            self.assertNotEqual(describe.settings_fingerprint(cfg, CLAIM), describe.settings_fingerprint(cfg, changed))
        self.assertEqual(describe.questions(CLAIM), describe.questions(changed))

    def test_a_substitute_needs_a_reason(self):
        bad = copy.deepcopy(CLAIM)
        del bad["population"]["categories"]["animals"]["why"]
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "claim.yaml").write_text(yaml.safe_dump(bad))
            with self.assertRaises(SystemExit):
                describe.load_claim(Path(d) / "claim.yaml")


def reference(i, abstract="An abstract.", types=()):
    ref = {"id": f"pmid-{i}", "pmid": str(i), "title": f"Paper {i}", "found_by": [{"date": "2026-12-26", "kind": "other", "how": "test"}]}
    ref["abstract"] = {"source": "PubMed", "fetched": "2026-12-26", "text": abstract} if abstract else "none"
    return {**ref, **({"publication_types": list(types)} if types else {})}


class WholeRun(unittest.TestCase):
    """The scripts from end to end in a temporary folder, with the answers put in the cache beforehand."""

    def run_all(self, answers):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            cfg = yaml.safe_load(describe.DEFAULT_CONFIG.read_text())
            cfg["prompts"]["out_dir"] = "prompts"
            cfg["screening"] |= {"cache": "cache.jsonl", "out_dir": "out"}
            (tmp / "config.yaml").write_text(yaml.safe_dump(cfg))
            (tmp / "prompts").mkdir()
            names = list(cfg["prompts"]["framings"])
            for n in names:
                (tmp / "prompts" / f"{n}.md").write_text(f"---\nid: {n}\n---\nDescribe it ({n}).\n")
            (tmp / "prompts" / "manifest.json").write_text(json.dumps(
                {"prompts": [{"id": n, "file": f"{n}.md", "generator": "g", "framing": n} for n in names]}))
            for ref, _ in answers:
                references.save(ref, tmp / "refs")
            with mock.patch.multiple(screen, ROOT=tmp), mock.patch.multiple(sort_step, ROOT=tmp), \
                    mock.patch.multiple(summarise, ROOT=tmp), \
                    mock.patch.multiple(describe, ROOT=tmp, DEFAULT_CONFIG=tmp / "config.yaml"), \
                    mock.patch.multiple(references, REFS=tmp / "refs"), \
                    mock.patch.object(sys, "argv", ["screen.py"]), \
                    mock.patch.object(llm, "run_batch", side_effect=AssertionError("a model would have been called")), \
                    redirect_stdout(StringIO()):
                cache, prompts = llm.Cache(tmp / "cache.jsonl"), describe.load_prompts(tmp / "prompts")
                for ref, by_model in answers:
                    rec = {"record_id": ref["id"], "title": ref["title"],
                           "abstract": ref["abstract"]["text"] if isinstance(ref["abstract"], dict) else ""}
                    for j in screen.make_jobs(cfg["screening"], [rec], prompts, lambda r: describe.user_message(CLAIM, r),
                                              describe.schema(CLAIM)):
                        a = by_model[j["meta"]["model_id"]]
                        cache.put({**j, "created": "", "mode": "test", "batch_id": None, "served_model": "test",
                                   "stop_reason": "end_turn" if a else "max_tokens", "parsed": a})
                screen.main()
                summarise.main()
                # sorting needs only the answers file: with the cache gone and a mark changed, everything is sorted again
                (tmp / "cache.jsonl").unlink()
                screen.main()  # nothing is left to ask
                stricter = copy.deepcopy(CLAIM)
                stricter["condition"]["categories"]["none"]["mark"] = "off"
                with mock.patch.object(describe, "load_claim", return_value=stricter):
                    sort_step.main()
                    self.resorted = {i: r["steps"]["screening"]["outcome"] for i, r in references.load_all(tmp / "refs").items()
                                     if "steps" in r}
                with (tmp / "out" / "corrections.csv").open("w", newline="") as f:  # a correction moves only its own study
                    w = csv.DictWriter(f, corrections.COLUMNS)
                    w.writeheader()
                    w.writerow(correction())
                sort_step.main()
                self.corrected = {i: r["steps"]["screening"]["outcome"] for i, r in references.load_all(tmp / "refs").items()
                                  if "steps" in r}
                summarise.main()
                self.corrected_summary = (tmp / "out" / "summary.md").read_text()
                self.sorted_twice = sort_step.main()
                (tmp / "out" / "corrections.csv").unlink()
                sort_step.main()  # and back
                summarise.main()
                refs = references.load_all(tmp / "refs")
                settings = describe.current_settings()
                return refs, {i: references.due(r, settings) for i, r in refs.items()}, references.flow_markdown(refs), \
                    (tmp / "out" / "summary.md").read_text(), (tmp / "out" / "answers.csv").read_text()

    def test_from_answers_to_files(self):
        def both(a):
            return {"haiku-5-5": a, "gpt-6-luna": a}
        good = answer(comparison())
        refs, due, flow, summary, rows = self.run_all([
            (reference(1), both(good)),
            (reference(2), {"haiku-5-5": good, "gpt-6-luna": answer(comparison(condition="none"))}),
            (reference(3), both(answer(exposed="no"))),
            (reference(4, abstract=""), both(good)),
            (reference(5, abstract="", types=["Comment", "Letter"]), both(good)),
            (reference(6, abstract="", types=["Letter"]), both(good)),
            (reference(7), both(answer(comparison(condition="some", differ="yes")))),
            (reference(8), {"haiku-5-5": good, "gpt-6-luna": None}),
            (reference(9), both(answer(comparison(condition="none")))),
        ])
        got = {i: r.get("steps", {}).get("screening", {}).get("outcome") for i, r in refs.items()}
        self.assertEqual(got, {"pmid-1": "direct", "pmid-2": "direct", "pmid-3": "out_of_scope", "pmid-4": "unresolved",
                               "pmid-5": "no_own_data", "pmid-6": "unresolved", "pmid-7": "separate", "pmid-8": None,
                               "pmid-9": "indirect"})
        self.assertEqual(self.resorted, {i: "out_of_scope" if i == "pmid-9" else o for i, o in got.items() if o})
        self.assertEqual(self.corrected, {i: "indirect" if i == "pmid-1" else o for i, o in got.items() if o})
        self.assertIn("none (the models: all). r (abstract; someone, 2026-12-27)", self.corrected_summary)
        self.assertEqual(self.sorted_twice, 0)
        self.assertEqual({i for i, d in due.items() if d == "screening"}, {"pmid-8"})
        self.assertIsNone(due["pmid-5"])
        for line in ("direct: 2<", "indirect: 1<", "unresolved: 2<", "Awaiting screening<br/>1", "exposure<br/>1"):
            self.assertIn(line, flow)
        self.assertIn("Population (training): haiku-5-5: all (3); gpt-6-luna: none (3)", summary)
        self.assertEqual(rows.count("\npmid-"), 54)
        select = extraction.selection()
        self.assertEqual({i for i, r in refs.items() if extraction.selected(r, select)}, {"pmid-1", "pmid-2", "pmid-9"})

        class D(overview.Data):
            def __init__(self):
                pass
        d = D()
        d.refs, d.status = refs, {i: references.standing(r, r.get("steps", {}).get("screening", {}).get("settings"))[0]
                                  for i, r in refs.items()}
        table = overview.combinations(d, CLAIM)
        self.assertIn("| Direct | **people** | **all** | **no statin** | **cardiorespiratory fitness** | 2 | [No author", table)
        self.assertIn("| Indirect | **people** | none | **no statin** | **cardiorespiratory fitness** | 1 |", table)
        self.assertIn("Indirect: 1<", overview.combination_figure(d, CLAIM))
        entries = run_figure.compare({}, refs)
        self.assertIn("2 direct, 1 indirect", run_figure.draw("t", entries, run_figure.Counter(), True, 0))


class FitnessReported(unittest.TestCase):
    def reported(self, *arms, comparison="A vs B"):
        rows = [{"arm": a, "outcome": "VO2max", "field": "change_pct", "value": "1"} for a in arms]
        d = types.SimpleNamespace(rows={"x": rows})
        return overview.fitness_reported(d, {"ref": "x", "arm": comparison}, {"VO2max": "yes"})

    def test_subgroups_count_only_when_both_sides_have_the_same_one(self):
        self.assertEqual(self.reported("A women", "A men", "B women", "B men"), "in numbers")
        self.assertEqual(self.reported("A women", "B men"), "no")
        self.assertEqual(self.reported("A women", "A men"), "no")
        self.assertEqual(self.reported("A women vs A men", "B women vs B men"), "no")

    def test_a_group_given_something_more_is_not_a_subgroup(self):
        self.assertEqual(self.reported("A + C", "B + C"), "no")


class Earlier(unittest.TestCase):
    def test_references_screened_before_the_tiers_still_read(self):
        ref = {**reference(1), "steps": {"screening": {"outcome": "include", "date": "2026-12-25", "by": "screener",
                                                       "text": references.fingerprint(reference(1)), "settings": "old",
                                                       "counts": {"m": {"include": 18, "unsure": 0, "exclude": 0}}}}}
        self.assertEqual(references.problems(ref, "pmid-1"), [])
        self.assertEqual(run_figure.place(ref), ("included", "abstract"))

    def test_the_first_question_is_frozen(self):
        q = screening.frozen()
        self.assertEqual(q["hash"], "816cfa043fbd")
        self.assertIn(q["inclusion_rule"], screening.user_message(q, {"title": "", "abstract": ""}))


if __name__ == "__main__":
    unittest.main()
