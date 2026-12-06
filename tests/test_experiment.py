"""experiment.py against the failure modes the drift audits found.

Each test builds an experiment in a temp dir from tests/fixtures/filled.md (a
fully decided definition) and drives the script in-process.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins" / "experiment" / "skills" / "experiment" / "scripts"))
import experiment as x  # noqa: E402

FILLED = (ROOT / "tests" / "fixtures" / "filled.md").read_text(encoding="utf-8")
FIXED = {
    "harness commit": "852f078",
    "model": "claude-sonnet-5-5",
    "configuration (lenses, mode, flags)": "three lenses, default mode",
    "shared rules and filters (matching, exclusion)": "none",
}


def run(*argv: str) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = x.main(["--now", "2026-11-08T01:00:00Z", *argv])
    return code, out.getvalue() + err.getvalue()


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        code, out = run("new", "checklist-ablation", "--root", str(self.tmp), "--date", "2026-11-08")
        self.assertEqual(code, 0, out)
        self.exp = self.tmp / "experiments" / "2026-11-08-checklist-ablation"
        self.doc = self.exp / "EXPERIMENT.md"

    def fill(self, text: str = FILLED) -> None:
        self.doc.write_text(text, encoding="utf-8")

    def log(self, arm: str = "control", commit: str = "2a05dca", **override: str) -> tuple[int, str]:
        fields = {**FIXED, **override}
        args = ["log", str(self.exp), "--arm", arm, "--commit", commit]
        for k, v in fields.items():
            args += ["--set", f"{k}={v}"]
        return run(*args)

    def score(self, rid: int, scorer: str = "s9f8e7d6", key: str = "k1a2b3c4") -> None:
        code, out = run("score", str(self.exp), "--run", str(rid), "--scorer", scorer,
                        "--key", key, "--value", "recall=70/95")
        self.assertEqual(code, 0, out)

    def checks(self) -> list[str]:
        return [f["check"] for f in x.check(self.exp)]

    def edit(self, old: str, new: str) -> None:
        text = self.doc.read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.doc.write_text(text.replace(old, new, 1), encoding="utf-8")

    def add_result(self, runs: str, same: str = "yes", key: str = "k1a2b3c4",
                   scorer: str = "s9f8e7d6") -> None:
        header = "|---|---|---|---|---|---|---|\n"
        self.edit(header, header + f"| recall | 70/95 | {runs} | {same} | {key} | {scorer} | none |\n")


class Scaffold(Base):
    def test_new_fills_slug_and_date(self) -> None:
        text = self.doc.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# EXPERIMENT: checklist-ablation\n"))
        self.assertIn("Opened: 2026-11-08", text)
        self.assertIn("Status: draft", text)

    def test_new_refuses_existing_and_bad_slug(self) -> None:
        self.assertEqual(run("new", "checklist-ablation", "--root", str(self.tmp),
                             "--date", "2026-11-08")[0], 2)
        self.assertEqual(run("new", "Bad_Slug", "--root", str(self.tmp))[0], 2)

    def test_layout_outside_experiments_dir(self) -> None:
        other = self.tmp / "elsewhere"
        shutil.copytree(self.exp, other)
        self.assertIn("layout", [f["check"] for f in x.check(other)])

    def test_layout_relative_path_from_inside(self) -> None:
        cwd = os.getcwd()
        try:
            os.chdir(self.exp)
            self.assertNotIn("layout", [f["check"] for f in x.check(Path("."))])
        finally:
            os.chdir(cwd)


class Freeze(Base):
    def test_template_is_undecided(self) -> None:
        code, out = run("freeze", str(self.exp))
        self.assertEqual(code, 2)
        self.assertIn("empty: Question", out)
        self.assertIn("unchosen 'interleaved / randomized / blocked'", out)
        self.assertFalse((self.exp / "ledger.jsonl").exists())
        self.assertIn("Status: draft", self.doc.read_text(encoding="utf-8"))

    def test_filled_fixture_is_decided(self) -> None:
        self.assertEqual(x.undecided(FILLED), [])

    def test_question_hint_is_not_a_choice(self) -> None:
        self.fill(FILLED.replace(
            "Question (one sentence, answerable yes/no or as a number):\n",
            "Question (one sentence, answerable yes/no or as a number): ", 1))
        self.assertEqual(x.undecided(self.doc.read_text(encoding="utf-8")), [])

    def test_header_only_table_is_undecided(self) -> None:
        self.fill(FILLED.replace("| none | | | |\n", "", 1))
        self.assertTrue(any("table 'artifact' has no rows" in u
                            for u in x.undecided(self.doc.read_text(encoding="utf-8"))))

    def test_key_version_must_agree(self) -> None:
        self.fill(FILLED.replace("version k1a2b3c4", "version k0000000", 1))
        code, out = run("freeze", str(self.exp))
        self.assertEqual(code, 2)
        self.assertIn("key version", out)

    def test_first_log_freezes(self) -> None:
        self.fill()
        code, out = self.log()
        self.assertEqual(code, 0, out)
        text = self.doc.read_text(encoding="utf-8")
        self.assertIn("Status: running", text)
        self.assertIn("Frozen at: 2026-11-08 01:00 UTC", text)
        kinds = [r["kind"] for r in x.read_ledger(self.exp)[0]]
        self.assertEqual(kinds, ["freeze", "run"])
        self.assertEqual(self.checks(), [])


class Runs(Base):
    def setUp(self) -> None:
        super().setUp()
        self.fill()

    def test_off_value_belongs_to_no_arm(self) -> None:
        code, out = self.log(**{"harness commit": "b78f478"})
        self.assertEqual(code, 0)  # recorded as it happened, flagged
        self.assertIn("WARN fixed-mismatch", out)
        self.assertEqual(self.checks(), ["fixed-mismatch"])

    def test_unknown_arm_and_wrong_commit(self) -> None:
        self.log(arm="sweep", commit="690ff38")
        self.log(arm="ablated", commit="2a05dca")
        self.assertEqual(sorted(self.checks()), ["commit-mismatch", "unknown-arm"])

    def test_short_and_long_commit_match(self) -> None:
        self.log(commit="2a05dca9f0e1")
        self.assertEqual(self.checks(), [])

    def test_log_refuses_unknown_and_instrument_fields(self) -> None:
        self.assertEqual(self.log(seed="3")[0], 2)
        self.assertEqual(self.log(**{"scorer version": "s1"})[0], 2)

    def test_score_refuses_unknown_run(self) -> None:
        self.log()
        self.assertEqual(run("score", str(self.exp), "--run", "9", "--scorer", "s")[0], 2)

    def test_run_scored_under_other_scorer(self) -> None:
        self.log()
        self.score(1, scorer="s0000000")
        self.assertEqual(self.checks(), ["instrument-mismatch"])

    def test_raw_must_exist(self) -> None:
        code, _ = run("log", str(self.exp), "--arm", "control", "--commit", "2a05dca",
                      "--raw", "runs/0001/report.md")
        self.assertEqual(code, 2)


class Drift(Base):
    def setUp(self) -> None:
        super().setUp()
        self.fill()
        self.log()

    def test_edit_after_freeze_needs_amendment(self) -> None:
        self.edit("- Random seed(s): none", "- Random seed(s): 1122")
        found = x.check(self.exp)
        self.assertEqual([f["check"] for f in found], ["frozen-edited"])
        self.assertEqual(found[0]["where"], "sections 5")
        code, out = run("amend", str(self.exp), "--what", "seed fixed at 1122",
                        "--data-seen", "no", "--runs", "none", "--comparable", "all")
        self.assertEqual(code, 0, out)
        self.assertIn("| seed fixed at 1122 | no | none | all |", self.doc.read_text(encoding="utf-8"))
        self.assertEqual(self.checks(), [])

    def test_comment_edits_are_not_drift(self) -> None:
        self.edit("## 5. Measures\n", "## 5. Measures\n\n<!-- note to self -->\n")
        self.assertEqual(self.checks(), [])

    def test_changed_question_is_a_new_experiment(self) -> None:
        self.edit("lower plant recall on go-svc?", "lower plant recall on inventory?")
        code, out = run("amend", str(self.exp), "--what", "fixture swap", "--data-seen", "yes",
                        "--runs", "all", "--comparable", "none")
        self.assertEqual(code, 2)
        self.assertIn("new experiment", out)

    def test_changed_primary_measure_is_a_new_experiment(self) -> None:
        self.edit("Primary measure (exactly one): plant recall",
                  "Primary measure (exactly one): extras per run")
        self.assertEqual(run("amend", str(self.exp), "--what", "m", "--data-seen", "yes",
                             "--runs", "all", "--comparable", "none")[0], 2)

    def test_removed_amendment_row(self) -> None:
        self.edit("- Random seed(s): none", "- Random seed(s): 1122")
        run("amend", str(self.exp), "--what", "seed fixed", "--data-seen", "no",
            "--runs", "none", "--comparable", "all")
        self.edit("| seed fixed | no | none | all |\n", "")
        self.assertEqual(self.checks(), ["amendment-removed"])

    def test_ledger_rewrite_breaks_chain(self) -> None:
        self.score(1)
        self.log()
        ledger = self.exp / "ledger.jsonl"
        lines = ledger.read_text(encoding="utf-8").splitlines()
        rec = json.loads(lines[2])
        rec["values"]["recall"] = "74/95"  # a bulk rescore overwriting in place
        lines[2] = json.dumps(rec)
        ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertEqual(self.checks(), ["ledger"])


class Results(Base):
    def setUp(self) -> None:
        super().setUp()
        self.fill()
        self.edit("Runs per arm: 3", "Runs per arm: 1")
        self.log()
        self.log(arm="ablated", commit="8ff9649")
        self.score(1)
        self.score(2)

    def test_clean_contrast(self) -> None:
        self.add_result("0001-0002")
        self.assertEqual(self.checks(), [])

    def test_pooled_across_harness_commits(self) -> None:
        self.log(**{"harness commit": "b78f478"})
        self.score(3)
        self.add_result("1-3")
        self.assertEqual(sorted(self.checks()),
                         ["fixed-mismatch", "result-claim", "result-pooled"])

    def test_cites_missing_run(self) -> None:
        self.add_result("0001, 0009")
        self.assertEqual(self.checks(), ["result-runs"])

    def test_scorer_with_no_scores_under_it(self) -> None:
        self.add_result("0001-0002", scorer="s1111111")
        self.assertIn("result-instrument", self.checks())

    def test_unversioned_figure(self) -> None:
        self.add_result("0001-0002", key="")
        self.assertEqual(self.checks(), ["result-unversioned"])

    def test_scorer_change_reopens_old_figures(self) -> None:
        self.add_result("0001-0002")
        self.edit("| scorer version | s9f8e7d6 |", "| scorer version | s2222222 |")
        code, out = run("amend", str(self.exp), "--what", "scorer s2222222", "--data-seen", "yes",
                        "--runs", "0001-0002 rescored", "--comparable", "none before")
        self.assertEqual(code, 0, out)
        self.assertIn("result-stale", self.checks())
        self.score(1, scorer="s2222222")
        self.score(2, scorer="s2222222")
        # rescore appended; the scores decisions were made on are still there
        scorers = [r["scorer"] for r in x.read_ledger(self.exp)[0] if r["kind"] == "score"]
        self.assertEqual(scorers, ["s9f8e7d6", "s9f8e7d6", "s2222222", "s2222222"])
        self.edit("| s9f8e7d6 | none |", "| s2222222 | none |")
        self.assertEqual(self.checks(), [])


class Incomplete(Base):
    """Two planned runs per arm; run 0005 is off-design and belongs to no arm."""

    def setUp(self) -> None:
        super().setUp()
        self.fill()
        self.edit("Runs per arm: 3", "Runs per arm: 2")
        self.log()
        self.log(arm="ablated", commit="8ff9649")
        self.log()
        self.log(arm="ablated", commit="8ff9649")
        self.log(**{"harness commit": "b78f478"})
        for rid in range(1, 6):
            self.score(rid)

    def test_full_sample_is_clean(self) -> None:
        self.add_result("0001-0004")
        self.assertEqual(self.checks(), ["fixed-mismatch"])

    def test_fewer_runs_than_planned(self) -> None:
        self.add_result("0001, 0002, 0004")
        self.assertEqual(self.checks(), ["fixed-mismatch", "result-incomplete"])

    def test_off_design_run_does_not_fill_the_arm(self) -> None:
        self.add_result("0001, 0005, 0002, 0004")
        self.assertIn("result-incomplete", self.checks())


class Close(Base):
    def setUp(self) -> None:
        super().setUp()
        self.fill()
        self.edit("Runs per arm: 3", "Runs per arm: 1")
        self.log()
        self.score(1)

    def test_close_needs_a_result(self) -> None:
        self.assertEqual(run("close", str(self.exp))[0], 2)

    def test_close_refused_on_findings(self) -> None:
        self.add_result("0001-0002")
        code, out = run("close", str(self.exp))
        self.assertEqual(code, 2)
        self.assertIn("result-runs", out)

    def test_close_then_no_more_runs(self) -> None:
        self.add_result("0001")
        code, out = run("close", str(self.exp))
        self.assertEqual(code, 0, out)
        self.assertIn("Status: closed", self.doc.read_text(encoding="utf-8"))
        self.assertEqual(self.log()[0], 2)
        self.assertEqual(self.checks(), [])


class Exposure(Base):
    def setUp(self) -> None:
        super().setUp()
        self.fill()
        (self.exp / "runs" / "0001").mkdir(parents=True)

    def log_raw(self, transcript: str) -> None:
        (self.exp / "runs" / "0001" / "transcript.jsonl").write_text(transcript)
        args = ["log", str(self.exp), "--arm", "control", "--commit", "2a05dca",
                "--raw", "runs/0001/transcript.jsonl"]
        for k, v in FIXED.items():
            args += ["--set", f"{k}={v}"]
        self.assertEqual(run(*args)[0], 0)

    def test_transcript_that_read_the_key(self) -> None:
        self.log_raw('{"tool_use": {"name": "Read", "input": {"file_path": "../eval/keys/go-svc.tsv"}}}')
        self.assertEqual(self.checks(), ["key-exposure"])

    def test_clean_transcript(self) -> None:
        self.log_raw('{"tool_use": {"name": "Read", "input": {"file_path": "main.go"}}}')
        self.assertEqual(self.checks(), [])


class Hooks(Base):
    def event(self, tool: str, **inp: object) -> dict:
        return {"tool_name": tool, "tool_input": inp, "cwd": str(self.tmp)}

    def test_guard_denies_ledger_edits(self) -> None:
        self.fill()
        self.log()
        ledger = str(self.exp / "ledger.jsonl")
        self.assertIn("append-only", x.guard(self.event("Edit", file_path=ledger,
                                                        old_string="a", new_string="b")))
        self.assertIn("append-only", x.guard(self.event("Write", file_path=ledger, content="")))

    def test_guard_denies_status_edits_only(self) -> None:
        self.fill()
        doc = str(self.doc)
        self.assertIn("Status", x.guard(self.event("Edit", file_path=doc,
                                                   old_string="Status: draft",
                                                   new_string="Status: running")))
        self.assertEqual(x.guard(self.event("Edit", file_path=doc,
                                            old_string="- Order: interleaved",
                                            new_string="- Order: randomized")), "")
        self.assertIn("Frozen at", x.guard(self.event(
            "MultiEdit", file_path=doc,
            edits=[{"old_string": "Frozen at: <YYYY-MM-DD HH:MM UTC, time of the first run>",
                    "new_string": "Frozen at: 2026-11-08 01:00 UTC"}])))

    def test_guard_ignores_files_outside_experiments(self) -> None:
        other = self.tmp / "ledger.jsonl"
        self.assertEqual(x.guard(self.event("Write", file_path=str(other), content="")), "")

    def test_session_context_lists_open_experiments(self) -> None:
        self.fill()
        self.log(**{"harness commit": "b78f478"})
        ctx = x.session_context(self.tmp)
        self.assertIn("experiments/2026-11-08-checklist-ablation: running, 1 finding(s)", ctx)
        self.assertIn("fixed-mismatch", ctx)

    def test_session_context_silent_without_experiments(self) -> None:
        self.assertEqual(x.session_context(self.tmp / "nowhere"), "")

    def test_hook_entry_point_emits_deny_json(self) -> None:
        self.fill()
        self.log()
        stdin = io.StringIO(json.dumps(self.event(
            "Write", file_path=str(self.exp / "ledger.jsonl"), content="")))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), unittest.mock.patch("sys.stdin", stdin):
            self.assertEqual(x.main(["hook", "guard"]), 0)
        decision = json.loads(out.getvalue())["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "deny")


class Template(unittest.TestCase):
    def test_every_choice_is_in_the_template(self) -> None:
        text = x.TEMPLATE.read_text(encoding="utf-8")
        for choice in x.CHOICES:
            self.assertIn(choice, text, choice)

    def test_sections_one_to_nine(self) -> None:
        sections = x.split_sections(x.TEMPLATE.read_text(encoding="utf-8"))
        self.assertEqual([k for k in sections if k], [str(n) for n in range(1, 10)])

    def test_fixture_matches_template_skeleton(self) -> None:
        """filled.md has the headings and table headers the parser relies on."""
        def skeleton(text: str) -> list:
            sections = x.split_sections(text)
            return [(n, [h for h, _ in x.tables(sections[n])]) for n in sections]
        self.assertEqual(skeleton(FILLED), skeleton(x.TEMPLATE.read_text(encoding="utf-8")))

if __name__ == "__main__":
    unittest.main()
