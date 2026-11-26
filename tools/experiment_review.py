#!/usr/bin/env python3
"""Bind ARIS experiment acceptance to a saved review and exact evidence bytes.

This checks file integrity and declared reviewer families, not reviewer authenticity
or the scientific truth of a claim. One orchestrator owns each ARIS run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "third_party/aris/tools"))
import run_state

PREFIX = "bigauto-evidence:"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_file(root: Path, name: str) -> Path:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("证据路径不能为空")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"证据必须是项目内已有文件：{name}")
    return path


def validate_review(root: Path, run_id: str, phase: dict, path: Path) -> dict:
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(record, dict):
        raise ValueError("评审回执必须是 JSON 对象")
    if record.get("run_id") != run_id or record.get("phase") != phase["phase"]:
        raise ValueError("评审回执对应的运行或阶段不一致")
    if record.get("verdict") != "yes" or not isinstance(record.get("reviewer"), str) or not record["reviewer"].strip():
        raise ValueError("只有有评审者身份的 yes 回执可验收；partial/no 先补证据或收窄结论")
    evidence = record.get("evidence")
    if not isinstance(evidence, dict) or not evidence:
        raise ValueError("评审回执必须列出证据文件及 SHA-256")
    checked = set()
    for name, expected in evidence.items():
        source = local_file(root, name)
        if digest(source) != expected:
            raise ValueError(f"证据已改变，需要重新评审：{name}")
        checked.add(source)
    if local_file(root, phase.get("artifact")) not in checked:
        raise ValueError("评审回执未包含当前阶段的主产物")
    return record


def accept(root: str, run_id: str, phase_name: str, review: str) -> dict:
    project = Path(root).resolve()
    state = run_state.load_run(root, run_id)
    phase = next((item for item in state["phases"] if item["phase"] == phase_name), None)
    if phase is None:
        raise ValueError(f"运行中没有阶段：{phase_name}")
    path = local_file(project, review)
    record = validate_review(project, run_id, phase, path)
    handle = PREFIX + path.relative_to(project).as_posix() + "#" + digest(path)
    # Upstream retains the family and phase-status checks; no force bypass is exposed.
    return run_state.accept(root, run_id, phase_name, handle, record["reviewer"])


def resume_point(root: str, run_id: str) -> dict | None:
    project = Path(root).resolve()
    state = run_state.load_run(root, run_id)
    for phase in state["phases"]:
        if phase["status"] == "accepted":
            handle = phase.get("verdict_id") or ""
            if not handle.startswith(PREFIX) or "#" not in handle:
                raise ValueError(f"阶段 {phase['phase']} 的旧验收没有文件指纹；核对原证据后补回执，不自动重跑实验")
            name, expected = handle[len(PREFIX):].rsplit("#", 1)
            path = local_file(project, name)
            if digest(path) != expected:
                raise ValueError(f"评审回执已改变，需要重新验收：{name}")
            record = validate_review(project, run_id, phase, path)
            if record["reviewer"] != phase.get("reviewer"):
                raise ValueError("状态中的评审者与回执不一致")
        elif phase["status"] == "skipped":
            continue
        else:
            # Same-family provisional is not a substitute for experiment acceptance.
            return phase
    return None


def main() -> int:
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
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError) as error:
        print(f"未通过：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
