import json
from pathlib import Path

from envdiff.cli import main


def write_pair(tmp_path: Path, left: str, right: str):
    a, b = tmp_path / "a.env", tmp_path / "b.env"
    a.write_text(left, encoding="utf-8")
    b.write_text(right, encoding="utf-8")
    return a, b


def test_json_contains_diff_and_hides_values(tmp_path, capsys):
    a, b = write_pair(tmp_path, "KEEP=1\nOLD=x\nREMOVED=1\n", "KEEP=1\nNEW=y\nOLD=z\n")
    assert main(["--json", str(a), str(b)]) == 1
    assert json.loads(capsys.readouterr().out) == {"changed": ["OLD"], "only_a": ["REMOVED"], "only_b": ["NEW"]}


def test_json_values_are_structured(tmp_path, capsys):
    a, b = write_pair(tmp_path, "OLD=x\n", "OLD=z\n")
    assert main(["--json", "--values", str(a), str(b)]) == 1
    assert json.loads(capsys.readouterr().out)["changed"] == [{"key": "OLD", "a": "x", "b": "z"}]


def test_json_identical_files_is_empty_and_success(tmp_path, capsys):
    a, b = write_pair(tmp_path, "A=1\n", "A=1\n")
    assert main(["--json", str(a), str(b)]) == 0
    assert json.loads(capsys.readouterr().out) == {"changed": [], "only_a": [], "only_b": []}


def test_json_read_error_is_stderr_and_status_two(tmp_path, capsys):
    a, b = tmp_path / "missing.env", tmp_path / "b.env"
    b.write_text("A=1\n", encoding="utf-8")
    assert main(["--json", str(a), str(b)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "envdiff:" in captured.err


def test_json_invalid_utf8_is_stderr_and_status_two(tmp_path, capsys):
    a, b = write_pair(tmp_path, "A=1\n", "A=1\n")
    a.write_bytes(b"A=\xff")
    assert main(["--json", str(a), str(b)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "envdiff:" in captured.err
