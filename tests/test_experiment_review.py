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
        review.run_state.mark_provisional(str(self.root), self.run, "pilot", "synthetic", "gpt-6.2")
        self.assertEqual(review.resume_point(str(self.root), self.run)["status"], "provisional")

    def test_outside_project_evidence_is_refused(self):
        with self.assertRaisesRegex(ValueError, "项目内"):
            review.local_file(self.root, "../outside.json")


if __name__ == "__main__":
    unittest.main()
