"""Local synthetic counterexamples for external review F1/F2/F8; no model calls."""
import concurrent.futures
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

REPO = Path.cwd()
if not (REPO / "tools/experiment_review.py").is_file():
    raise SystemExit("Run this script from the BigAuto repository root.")
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("experiment_review", REPO / "tools/experiment_review.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
state = review.run_state
results = {
    "repo": str(REPO),
    "baseline": "fd0dbd583185c921ba23ce1f4dfd369ab76a32b6",
    "evidence_kind": "local synthetic API and CLI execution; model names are fixture fields, no external model calls",
}


def cli(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run([sys.executable, str(REPO / "tools/experiment_review.py"), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=20)
    return {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}


def setup(root, artifact="A.md"):
    for name in ("A.md", "B.md"):
        (root / name).write_text("synthetic artifact " + name, encoding="utf-8")
    state.start_run(str(root), "fixture", ["pilot", "main"], executor="codex")
    state.set_status(str(root), "fixture", "pilot", "done", artifact=artifact)
    record = {"run_id": "fixture", "phase": "pilot", "reviewer": "gemini", "verdict": "yes",
              "evidence": {name: review.digest(root / name) for name in ("A.md", "B.md")},
              "note": "synthetic fixture identity, not an actual external review"}
    (root / "review.json").write_text(json.dumps(record), encoding="utf-8")
    return record


with tempfile.TemporaryDirectory(prefix="bigauto-f1-") as tmp:
    root = Path(tmp)
    record = setup(root)
    review.accept(str(root), "fixture", "pilot", "review.json")
    before = state.load_run(str(root), "fixture")
    (root / "A.md").write_text("changed synthetic evidence", encoding="utf-8")
    failed = cli("resume", root, "fixture")
    unchanged = before == state.load_run(str(root), "fixture")
    # A new synthetic review represents a completed re-review; this is not automatic acceptance.
    record["evidence"]["A.md"] = review.digest(root / "A.md")
    (root / "review-v2.json").write_text(json.dumps(record), encoding="utf-8")
    repaired = cli("accept", root, "fixture", "pilot", "review-v2.json")
    resumed = cli("resume", root, "fixture")
    assert failed["returncode"] == 1 and unchanged
    assert repaired["returncode"] == 0 and json.loads(resumed["stdout"])["phase"] == "main"
    results["F1"] = {"changed_evidence_resume": failed, "state_unchanged": unchanged,
                     "after_explicit_new_review_accept_code": repaired["returncode"],
                     "after_explicit_new_review_resume": resumed,
                     "file_identified": "A.md" in failed["stderr"],
                     "phase_explicit_in_error": "pilot" in failed["stderr"]}

with tempfile.TemporaryDirectory(prefix="bigauto-f2-empty-") as tmp:
    root = Path(tmp)
    setup(root, artifact=None)
    rejected = cli("accept", root, "fixture", "pilot", "review.json")
    current = state.load_run(str(root), "fixture")["phases"][0]
    assert rejected["returncode"] == 1 and current["status"] == "done" and current["artifact"] is None
    results["F2_empty_artifact"] = {"accept": rejected, "phase_after": current}

with tempfile.TemporaryDirectory(prefix="bigauto-f2-switch-") as tmp:
    root = Path(tmp)
    setup(root)
    review.accept(str(root), "fixture", "pilot", "review.json")
    before = state.load_run(str(root), "fixture")["phases"][0]
    state.set_status(str(root), "fixture", "pilot", "done", artifact="B.md")
    after = state.load_run(str(root), "fixture")["phases"][0]
    resumed = cli("resume", root, "fixture")
    try:
        state.set_status(str(root), "fixture", "pilot", "accepted", artifact="B.md")
        forbidden_error = None
    except ValueError as exc:
        forbidden_error = str(exc)
    assert before["status"] == "accepted" and after["status"] == "done"
    assert json.loads(resumed["stdout"])["phase"] == "pilot" and forbidden_error
    results["F2_switch_artifact"] = {
        "receipt_includes_both_A_and_B": True, "phase_before": before, "phase_after_set_done_B": after,
        "resume": resumed, "set_status_accepted_rejected": forbidden_error,
        "normal_api_skips_changed_phase": False,
    }

with tempfile.TemporaryDirectory(prefix="bigauto-f8-") as tmp:
    state.start_run(tmp, "concurrent", ["one", "two"], executor="codex")
    original_load = state._load
    barrier = threading.Barrier(2, timeout=10)

    def synchronized_load(root, run_id):
        snapshot = original_load(root, run_id)
        # Force both writers to read the old snapshot; public mutation APIs are unchanged.
        barrier.wait()
        return snapshot

    state._load = synchronized_load
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            calls = [pool.submit(state.set_status, tmp, "concurrent", phase, "done") for phase in ("one", "two")]
            [call.result(timeout=15) for call in calls]
    finally:
        state._load = original_load
    final = state.load_run(tmp, "concurrent")
    completed = sum(phase["status"] == "done" for phase in final["phases"])
    assert state.fcntl is None and completed == 1
    results["F8"] = {"fcntl_is_none": state.fcntl is None,
                     "test_kind": "forced two-writer interleaving outside documented single-writer contract",
                     "completed_mutation_calls": 2, "retained_done_phases": completed,
                     "final_phases": final["phases"], "json_is_readable": True,
                     "adapter_only_lock_would_not_cover_direct_set_status": True}

path = OUT / "experiment-counterexamples.json"
path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"saved": str(path), "assertions": "all passed", "cases": list(results)[3:]}, ensure_ascii=False))
