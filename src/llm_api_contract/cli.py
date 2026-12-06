# -*- coding: utf-8 -*-
"""CLI：check / report。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .checker import check_record, summarize
from .report import build_report


def _load(path: Path) -> list[dict]:
    """读取 JSONL 记录；坏行跳过并计数，不让整份契约检查崩掉。

    契约检查的输入是逐调用记录，文件被截断或写坏时，
    其余记录仍应可被检查 —— 一行坏掉不该让整个工具不可用。
    """
    lines = [x for x in path.read_text(encoding="utf-8").splitlines()
             if x.strip() and not x.lstrip().startswith("#")]
    records: list[dict] = []
    damaged = 0
    for line in lines:
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            damaged += 1
    if damaged:
        print(f"警告：{path} 有 {damaged} 行无法解析，已跳过", file=sys.stderr)
    return records


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="llm-api-contract")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("check")
    p1.add_argument("path", type=Path)
    p1.add_argument("--json", type=Path, default=None)

    p2 = sub.add_parser("report")
    p2.add_argument("path", type=Path)
    p2.add_argument("--json", type=Path, default=None)

    args = ap.parse_args(argv)
    records = _load(args.path)

    if args.cmd == "check":
        s = summarize(records)
        print(json.dumps(s, ensure_ascii=False, indent=2))
        for r in records:
            for v in check_record(r):
                print(f"{r.get('call_id')}\t{v['code']}\t{v['message']}")
        if args.json:
            args.json.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0 if s["clean"] else 1

    report = build_report(records)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
