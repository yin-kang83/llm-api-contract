# -*- coding: utf-8 -*-
from llm_api_contract import build_report, check_record, summarize


def test_package_import_and_check():
    r = {
        "call_id": "c1",
        "provider": "deepseek",
        "protocol": "chat",
        "dataset": "gsm8k",
        "problem_id": "gsm8k:test:1",
        "terminal_event": True,
        "terminal_event_type": "stop",
        "visible_text_chars": 10,
        "failure_reason": "",
        "usage": {"input": 10, "output": 5},
        "first_token_s": 0.5,
        "first_token_definition": "visible_text",
        "stream_event_count": 10,
        "latency_s": 1.0,
    }
    assert check_record(r) == []
    assert summarize([r])["clean"] is True
    assert build_report([r])["summary"]["total"] == 1


def test_load_skips_corrupt_lines(tmp_path):
    """坏行不能让整个契约检查崩掉 —— 其余记录仍应可查。"""
    from llm_api_contract.cli import _load
    path = tmp_path / "records.jsonl"
    path.write_text(
        '{"call_id":"a","terminal_event":true,"terminal_event_type":"stop",'
        '"usage":{"input":1,"output":2}}' + "\n" +
        '{"call_id": "b", "usage": {"input": 3',
        encoding="utf-8")
    records = _load(path)
    assert len(records) == 1
    assert records[0]["call_id"] == "a"
