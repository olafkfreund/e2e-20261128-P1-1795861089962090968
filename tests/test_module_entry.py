# Criterion (AC#3): main and python -m wordfreq read from stdin by default.
# Subtask: Verify `python -m wordfreq` reads stdin, prints sorted TSV,
# and exits 2 on a missing file.

import subprocess
import sys

import pytest


def _run_module(args, stdin_text=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=60,
    )


def _split_row(line):
    return line.split("\t")


def test_module_entry_reads_stdin_by_default_prints_output():
    result = _run_module([], stdin_text="a b a\n")
    assert result.stdout.strip() != ""


def test_module_entry_stdout_is_tsv_for_stdin_input():
    result = _run_module([], stdin_text="a b a\n")
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    assert lines
    assert all("\t" in line for line in lines)


def test_module_entry_stdout_is_sorted_for_stdin_input():
    result = _run_module([], stdin_text="b a a\n")
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    first_index = next(i for i, line in enumerate(lines) if "a" in _split_row(line))
    second_index = next(i for i, line in enumerate(lines) if "b" in _split_row(line))
    assert first_index < second_index


def test_module_entry_missing_file_exits_with_code_2(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = _run_module([str(missing)])
    assert result.returncode == 2
