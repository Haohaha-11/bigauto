#!/usr/bin/env python3
"""Bind ARIS experiment acceptance to a saved review and exact evidence bytes.

This checks file integrity and declared reviewer families, not reviewer authenticity
or the scientific truth of a claim. One orchestrator owns each ARIS run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "third_party/aris/tools"))
import run_state

PREFIX = "bigauto-evidence:"
SHA256_RE = re.compile(r"[0-9a-fA-F]{64}")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_file(root: Path, name: str, *, require_relative: bool = False) -> Path:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("证据路径不能为空")
    raw = Path(name)
    if require_relative and raw.is_absolute():
        raise ValueError(f"证据路径必须相对研究项目根目录：{name}")
    path = (root / raw).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"证据必须是项目内已有文件：{name}")
    return path


def _validate_state(state: object) -> dict:
    if not isinstance(state, dict) or not isinstance(state.get("phases"), list):
        raise ValueError("运行状态文件格式无效：缺少 phases 列表")
    for item in state["phases"]:
        if not isinstance(item, dict) or not isinstance(item.get("phase"), str) or not isinstance(item.get("status"), str):
            raise ValueError("运行状态文件格式无效：阶段记录缺少 phase 或 status")
    return state


def _check_reviewer_independence(state: dict, phase: dict, reviewer: str) -> None:
    reviewer_family = run_state.model_family(reviewer)
    if reviewer_family == "deterministic":
        return
    executor_model = phase.get("executor_model") or state.get("executor_model") or "claude"
    executor_family = run_state.model_family(executor_model)
    if executor_family == "unknown" or reviewer_family == "unknown":
        raise ValueError(f"无法核验跨家族评审身份（executor={executor_model}, reviewer={reviewer}）")
    if reviewer_family == executor_family:
        raise ValueError(f"同家族自评不可通过验收复核（executor={executor_model}, reviewer={reviewer}）")


def validate_review(root: Path, run_id: str, phase: dict, path: Path) -> dict:
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(record, dict):
        raise ValueError("评审回执必须是 JSON 对象")
    if record.get("run_id") != run_id or record.get("phase") != phase["phase"]:
        raise ValueError("评审回执对应的运行或阶段不一致")
    reviewer = record.get("reviewer")
    if record.get("verdict") != "yes" or not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("只有有评审者身份的 yes 回执可验收；partial/no 先补证据或收窄结论")
    reviewer_clean = reviewer.strip()
    lower = reviewer_clean.lower()
    if lower == "deterministic" or (lower.startswith("deterministic:") and not reviewer_clean.split(":", 1)[1].strip()):
        raise ValueError("确定性评审者必须注明具体检查器名称，例如 deterministic:pytest")
    evidence = record.get("evidence")
    if not isinstance(evidence, dict) or not evidence:
        raise ValueError("评审回执必须列出证据文件及 SHA-256")
    checked = set()
    for name, expected in evidence.items():
        source = local_file(root, name, require_relative=True)
        if not isinstance(expected, str) or not SHA256_RE.fullmatch(expected.strip()):
            raise ValueError(f"证据 SHA-256 格式无效：{name}")
        if digest(source) != expected.strip().lower():
            raise ValueError(f"证据已改变，需要重新评审：{name}")
        checked.add(source)
    artifact = phase.get("artifact")
    if not isinstance(artifact, str) or not artifact.strip():
        raise ValueError(f"当前阶段 {phase['phase']} 未记录主产物 artifact")
    if local_file(root, artifact) not in checked:
        raise ValueError("评审回执未包含当前阶段的主产物")
    record = dict(record)
    record["reviewer"] = reviewer_clean
    return record


def accept(root: str, run_id: str, phase_name: str, review: str) -> dict:
    project = Path(root).resolve()
    state = _validate_state(run_state.load_run(root, run_id))
    phase = next((item for item in state["phases"] if item["phase"] == phase_name), None)
    if phase is None:
        raise ValueError(f"运行中没有阶段：{phase_name}")
    if phase["status"] not in ("done", "accepted", "provisional"):
        raise ValueError(f"阶段 {phase_name} 当前状态为 {phase['status']}，需先完成并设为 done 才能验收")
    path = local_file(project, review)
    record = validate_review(project, run_id, phase, path)
    handle = PREFIX + path.relative_to(project).as_posix() + "#" + digest(path)
    # Upstream retains the family and phase-status checks; no force bypass is exposed.
    return run_state.accept(root, run_id, phase_name, handle, record["reviewer"])


def resume_point(root: str, run_id: str) -> dict | None:
    project = Path(root).resolve()
    state = _validate_state(run_state.load_run(root, run_id))
    for phase in state["phases"]:
        if phase["status"] == "accepted":
            handle = phase.get("verdict_id")
            if not isinstance(handle, str) or not handle.startswith(PREFIX) or "#" not in handle:
                raise ValueError(f"阶段 {phase['phase']} 的旧验收没有文件指纹；核对原证据后补回执，不自动重跑实验")
            name, expected = handle[len(PREFIX):].rsplit("#", 1)
            path = local_file(project, name, require_relative=True)
            if not SHA256_RE.fullmatch(expected.strip()):
                raise ValueError(f"评审回执 SHA-256 格式无效：{name}")
            if digest(path) != expected.strip().lower():
                raise ValueError(f"评审回执已改变，需要重新验收：{name}")
            record = validate_review(project, run_id, phase, path)
            stored_reviewer = phase.get("reviewer")
            if not isinstance(stored_reviewer, str) or record["reviewer"] != stored_reviewer.strip():
                raise ValueError("状态中的评审者与回执不一致")
            _check_reviewer_independence(state, phase, record["reviewer"])
        elif phase["status"] == "skipped":
            continue
        else:
            # Same-family provisional is not a substitute for experiment acceptance.
            return phase
    return None


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="实验验收与续跑前的证据完整性检查")
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("accept", "resume"):
        item = sub.add_parser(command)
        item.add_argument("root")
        item.add_argument("run_id")
        if command == "accept":
            item.add_argument("phase")
            item.add_argument("review")
    args = parser.parse_args()
    try:
        result = (accept(args.root, args.run_id, args.phase, args.review)
                  if args.command == "accept" else resume_point(args.root, args.run_id))
    except (ValueError, OSError, KeyError) as error:
        print(f"未通过：{error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
