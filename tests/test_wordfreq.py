"""Unit and CLI tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parent.parent


def _write(tmp_path: Path, text: str, name: str = "input.txt") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def _run_module(args: list[str], stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


# --- count_words: ranking and tie-breaking ---------------------------------


def test_count_words_breaks_ties_alphabetically() -> None:
    text = "pear apple fig fig pear kiwi"
    assert count_words(text) == [
        ("fig", 2),
        ("pear", 2),
        ("apple", 1),
        ("kiwi", 1),
    ]


def test_count_words_tie_break_is_stable_under_top() -> None:
    text = "pear apple fig fig pear kiwi"
    assert count_words(text, top=2) == [("fig", 2), ("pear", 2)]
    assert count_words(text, top=3) == [("fig", 2), ("pear", 2), ("apple", 1)]


def test_count_words_ignores_input_order_for_ties() -> None:
    assert count_words("b a") == count_words("a b") == [("a", 1), ("b", 1)]


def test_count_words_empty_text_returns_empty_list() -> None:
    assert count_words("") == []


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("a b c", top=0) == []


# --- count_words: tokenisation and filters ---------------------------------


def test_count_words_extracts_only_ascii_alphanumeric_tokens() -> None:
    text = "don't stop-me café_x 42 42"
    assert count_words(text) == [
        ("42", 2),
        ("caf", 1),
        ("don", 1),
        ("me", 1),
        ("stop", 1),
        ("t", 1),
        ("x", 1),
    ]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Apple APPLE apple") == [("apple", 3)]


def test_count_words_preserves_case_when_ignore_case_is_false() -> None:
    assert count_words("Apple apple APPLE", ignore_case=False) == [
        ("APPLE", 1),
        ("Apple", 1),
        ("apple", 1),
    ]


def test_count_words_filters_by_min_len() -> None:
    assert count_words("a an the cat at", min_len=2) == [
        ("an", 1),
        ("at", 1),
        ("cat", 1),
        ("the", 1),
    ]


def test_count_words_applies_min_len_before_top() -> None:
    assert count_words("a bb bb cc", min_len=2, top=1) == [("bb", 2)]


@pytest.mark.parametrize("min_len", [0, -3])
def test_count_words_rejects_min_len_below_one(min_len: int) -> None:
    with pytest.raises(ValueError, match="min_len must be >= 1"):
        count_words("a", min_len=min_len)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match="top must be >= 0"):
        count_words("a", top=-1)


# --- format_table ----------------------------------------------------------


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


def test_format_table_single_row_has_no_trailing_newline() -> None:
    assert format_table([("apple", 3)]) == "apple\t3"


# --- CLI: output framing ---------------------------------------------------


def test_cli_tsv_output_ends_with_single_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "b a a")
    assert main([str(path)]) == 0
    out = capsys.readouterr().out
    assert out == "a\t2\nb\t1\n"
    assert not out.endswith("\n\n")


def test_cli_empty_tsv_output_prints_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "!!! ... ---")
    assert main([str(path)]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_json_output_is_array_with_single_trailing_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "b a a")
    assert main([str(path), "--json"]) == 0
    out = capsys.readouterr().out
    assert out.endswith("\n")
    assert not out.endswith("\n\n")
    assert json.loads(out) == [
        {"word": "a", "count": 2},
        {"word": "b", "count": 1},
    ]


def test_cli_json_empty_input_prints_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "")
    assert main([str(path), "--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


def test_cli_top_zero_succeeds_with_no_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "a b c")
    assert main([str(path), "--top", "0"]) == 0
    assert capsys.readouterr().out == ""


# --- CLI: tie-breaking and --case-sensitive --------------------------------


def test_cli_tie_break_is_alphabetical(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "pear apple fig fig pear kiwi")
    assert main([str(path)]) == 0
    assert capsys.readouterr().out == "fig\t2\npear\t2\napple\t1\nkiwi\t1\n"


def test_cli_lowercases_by_default(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "Cat cat CAT cat")
    assert main([str(path)]) == 0
    assert capsys.readouterr().out == "cat\t4\n"


def test_cli_case_sensitive_keeps_case_distinct(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "Cat cat CAT cat")
    assert main([str(path), "--case-sensitive"]) == 0
    assert capsys.readouterr().out == "cat\t2\nCAT\t1\nCat\t1\n"


def test_cli_case_sensitive_with_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "Cat cat")
    assert main([str(path), "--case-sensitive", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == [
        {"word": "Cat", "count": 1},
        {"word": "cat", "count": 1},
    ]


# --- CLI: default stdin ----------------------------------------------------


def test_cli_reads_stdin_when_no_path_given(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("one two two\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "two\t2\none\t1\n"


def test_cli_reads_stdin_when_path_is_dash(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("one two two\n"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "two\t2\none\t1\n"


def test_cli_stdin_honours_top_and_json(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("one two two\n"))
    assert main(["--top", "1", "--json"]) == 0
    assert capsys.readouterr().out == '[{"word": "two", "count": 2}]\n'


# --- CLI: argument validation ---------------------------------------------


@pytest.mark.parametrize(
    "args",
    [
        ["--top", "-1"],
        ["--min-len", "0"],
        ["--min-len", "-2"],
        ["--top", "many"],
        ["--min-len", "short"],
        ["--no-such-option"],
    ],
)
def test_cli_invalid_arguments_exit_2_with_stderr(
    args: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("a b"))
    assert main(args) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_negative_top_reports_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "a b")
    assert main([str(path), "--top", "-1"]) == 2
    assert "top must be >= 0" in capsys.readouterr().err


def test_cli_zero_min_len_reports_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _write(tmp_path, "a b")
    assert main([str(path), "--min-len", "0"]) == 2
    assert "min_len must be >= 1" in capsys.readouterr().err


# --- CLI: missing file -----------------------------------------------------


def test_cli_missing_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "does-not-exist.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "cannot read" in captured.err


# --- python -m wordfreq ----------------------------------------------------


def test_python_m_wordfreq_reads_stdin_by_default() -> None:
    result = _run_module([], stdin="a a b\n")
    assert result.returncode == 0
    assert result.stdout == "a\t2\nb\t1\n"
    assert result.stderr == ""


def test_python_m_wordfreq_json_with_top() -> None:
    result = _run_module(["--json", "--top", "1"], stdin="x y y")
    assert result.returncode == 0
    assert result.stdout == '[{"word": "y", "count": 2}]\n'


def test_python_m_wordfreq_empty_tsv_prints_nothing() -> None:
    result = _run_module([], stdin="... ---")
    assert result.returncode == 0
    assert result.stdout == ""


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    result = _run_module([str(tmp_path / "missing.txt")])
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""


def test_python_m_wordfreq_invalid_top_exits_2() -> None:
    result = _run_module(["--top", "-1"], stdin="a")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
