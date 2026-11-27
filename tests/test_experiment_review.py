"""Synthetic state/receipt cases; none of these are scientific experiment results."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("experiment_review", Path(__file__).resolve().parents[1] / "tools/experiment_review.py")
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class ExperimentReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.run = "synthetic"
        self.artifact = self.root / "PILOT.md"
        self.artifact.write_text("Synthetic pilot, not a research result", encoding="utf-8")
        self.data = self.root / "frozen.json"
        self.data.write_text('[1, 0, null]', encoding="utf-8")
        review.run_state.start_run(str(self.root), self.run, ["pilot", "main"], executor="codex")
        review.run_state.set_status(str(self.root), self.run, "pilot", "done", artifact="PILOT.md")
        self.receipt = {
            "run_id": self.run, "phase": "pilot", "verdict": "yes", "reviewer": "gemini",
            "evidence": {"PILOT.md": review.digest(self.artifact), "frozen.json": review.digest(self.data)},
            "note": "Synthetic reviewer identity; no external model was called",
        }
        self.write_receipt()

    def write_receipt(self):
        (self.root / "review.json").write_text(json.dumps(self.receipt), encoding="utf-8")

    def accept(self):
        return review.accept(str(self.root), self.run, "pilot", "review.json")

    def test_valid_evidence_advances_to_main(self):
        self.accept()
        self.assertEqual(review.resume_point(str(self.root), self.run)["phase"], "main")

    def test_done_and_failed_remain_resume_targets(self):
        for status in ("done", "failed"):
            review.run_state.set_status(str(self.root), self.run, "pilot", status)
            self.assertEqual(review.resume_point(str(self.root), self.run)["phase"], "pilot")

    def test_failed_cannot_be_accepted(self):
        review.run_state.set_status(str(self.root), self.run, "pilot", "failed")
        with self.assertRaises(ValueError):
            self.accept()

    def test_missing_artifact_cannot_be_accepted(self):
        self.artifact.unlink()
        with self.assertRaisesRegex(ValueError, "已有文件"):
            self.accept()

    def test_missing_review_cannot_be_accepted(self):
        (self.root / "review.json").unlink()
        with self.assertRaisesRegex(ValueError, "已有文件"):
            self.accept()

    def test_same_family_self_review_is_refused(self):
        self.receipt["reviewer"] = "gpt-6.2"
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "same-family"):
            self.accept()

    def test_partial_and_no_do_not_pass(self):
        for verdict in ("partial", "no"):
            self.receipt["verdict"] = verdict
            self.write_receipt()
            with self.assertRaisesRegex(ValueError, "yes"):
                self.accept()

    def test_wrong_stage_does_not_pass(self):
        self.receipt["phase"] = "another-pilot"
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "不一致"):
            self.accept()

    def test_unreviewed_primary_artifact_does_not_pass(self):
        del self.receipt["evidence"]["PILOT.md"]
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "主产物"):
            self.accept()

    def test_changed_frozen_input_blocks_resume_without_rewriting_state(self):
        self.accept()
        state = review.run_state.load_run(str(self.root), self.run)
        self.data.write_text('[1, 1, 1]', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "证据已改变"):
            review.resume_point(str(self.root), self.run)
        self.assertEqual(review.run_state.load_run(str(self.root), self.run), state)

    def test_changed_artifact_blocks_resume(self):
        self.accept()
        self.artifact.write_text("A different conclusion", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "证据已改变"):
            review.resume_point(str(self.root), self.run)

    def test_changed_review_blocks_resume(self):
        self.accept()
        self.receipt["reviewer"] = "qwen"
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "回执已改变"):
            review.resume_point(str(self.root), self.run)

    def test_legacy_acceptance_does_not_silently_skip(self):
        review.run_state.accept(str(self.root), self.run, "pilot", "missing.json", "gemini")
        with self.assertRaisesRegex(ValueError, "旧验收"):
            review.resume_point(str(self.root), self.run)

    def test_provisional_is_not_accepted_even_if_upstream_policy_advances(self):
        adv_run = "synthetic-adv"
        review.run_state.start_run(str(self.root), adv_run, ["pilot", "main"], executor="codex", provisional_advances=True)
        review.run_state.set_status(str(self.root), adv_run, "pilot", "done", artifact="PILOT.md")
        review.run_state.mark_provisional(str(self.root), adv_run, "pilot", "synthetic", "gpt-6.2")
        # Upstream resume advances past provisional when policy allows it, but BigAuto review gate must still stop here.
        self.assertEqual(review.run_state.resume_point(str(self.root), adv_run)["phase"], "main")
        self.assertEqual(review.resume_point(str(self.root), adv_run)["status"], "provisional")

    def test_outside_project_evidence_is_refused(self):
        with self.assertRaisesRegex(ValueError, "项目内"):
            review.local_file(self.root, "../outside.json")

    def test_uppercase_sha256_accepted_and_invalid_format_rejected(self):
        self.receipt["evidence"]["PILOT.md"] = review.digest(self.artifact).upper()
        self.write_receipt()
        self.accept()
        self.assertEqual(review.resume_point(str(self.root), self.run)["phase"], "main")
        self.receipt["evidence"]["PILOT.md"] = "not-a-sha256"
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.accept()

    def test_bare_deterministic_and_absolute_evidence_paths_rejected(self):
        for bad_reviewer in ("deterministic", "deterministic:", "deterministic:   "):
            self.receipt["reviewer"] = bad_reviewer
            self.write_receipt()
            with self.assertRaisesRegex(ValueError, "检查器"):
                self.accept()
        self.receipt["reviewer"] = "gemini"
        self.receipt["evidence"] = {str(self.artifact.resolve()): review.digest(self.artifact)}
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "相对"):
            self.accept()

    def test_resume_rechecks_cross_family_independence_and_corrupt_state(self):
        self.receipt["reviewer"] = "gpt-5.1"
        self.write_receipt()
        state_path = self.root / ".aris" / "runs" / f"{self.run}.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["phases"][0]["status"] = "accepted"
        state["phases"][0]["reviewer"] = "gpt-5.1"
        state["phases"][0]["verdict_id"] = "bigauto-evidence:review.json#" + review.digest(self.root / "review.json")
        state_path.write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "同家族"):
            review.resume_point(str(self.root), self.run)
        for bad_state in ("[]", "null", '{"phases": null}', '{"phases": [123]}'):
            state_path.write_text(bad_state, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "格式无效"):
                review.resume_point(str(self.root), self.run)

    def test_unset_artifact_and_pending_phase_report_clear_errors(self):
        review.run_state.start_run(str(self.root), "noart", ["pilot"], executor="codex")
        with self.assertRaisesRegex(ValueError, "pending"):
            review.accept(str(self.root), "noart", "pilot", "review.json")
        review.run_state.set_status(str(self.root), "noart", "pilot", "done")
        self.receipt["run_id"] = "noart"
        self.write_receipt()
        with self.assertRaisesRegex(ValueError, "artifact"):
            review.accept(str(self.root), "noart", "pilot", "review.json")

    def test_cli_non_utf8_console_does_not_fail_after_accept(self):
        import os, subprocess, sys
        cn_dir = self.root / "中文阶段"
        cn_dir.mkdir()
        cn_art = cn_dir / "报告.md"
        cn_art.write_text("Synthetic Chinese artifact", encoding="utf-8")
        cn_run = "cn-run"
        review.run_state.start_run(str(self.root), cn_run, ["pilot", "main"], executor="codex")
        review.run_state.set_status(str(self.root), cn_run, "pilot", "done", artifact="中文阶段/报告.md")
        rev_path = cn_dir / "rev.json"
        rev_path.write_text(json.dumps({
            "run_id": cn_run, "phase": "pilot", "verdict": "yes", "reviewer": " gemini-2.5-pro ",
            "evidence": {"中文阶段/报告.md": review.digest(cn_art)},
        }, ensure_ascii=False), encoding="utf-8")
        env = dict(os.environ, PYTHONUTF8="0", PYTHONIOENCODING="cp1252")
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve().parents[1] / "tools/experiment_review.py"),
             "accept", str(self.root), cn_run, "pilot", "中文阶段/rev.json"],
            env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        saved = review.run_state.load_run(str(self.root), cn_run)
        self.assertEqual(saved["phases"][0]["reviewer"], "gemini-2.5-pro")


if __name__ == "__main__":
    unittest.main()
