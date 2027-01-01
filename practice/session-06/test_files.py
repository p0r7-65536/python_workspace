"""Tests for copied session 3 file helpers."""

import json

import pytest

from files_and_errors import dump_json, load_json, read_text, write_text


def test_write_and_read_utf8_text(tmp_path):
    path = tmp_path / "notes" / "sample.txt"
    content = "café, 你好, and a dash —\n"
    write_text(path, content)
    assert read_text(path) == content


def test_read_text_raises_when_file_is_missing(tmp_path):
    missing = tmp_path / "does-not-exist.txt"
    with pytest.raises(FileNotFoundError):
        read_text(missing)


def test_dump_and_load_json_round_trip(tmp_path):
    path = tmp_path / "inventory.json"
    payload = {"title": "session-06", "items": [{"name": "notebook", "qty": 2}]}
    dump_json(path, payload)
    assert load_json(path) == payload
    raw = path.read_text(encoding="utf-8")
    assert raw.endswith("\n")
    assert json.loads(raw) == payload
