# AC#3: read stdin by default or '-', honor options, TSV terminated with \n, return 0
#
# Criterion (subtask main-stdin-default-and-dash): main reads sys.stdin when no
# path or '-' is given, honors --case-sensitive/--top/--min-len, and ends a
# non-empty TSV output with a single final newline. main returns 0.

import io
import sys

import pytest

from wordfreq.cli import main


SAMPLE_TEXT = "the quick brown fox jumps over the lazy dog the end\n"


@pytest.fixture
def stdin_with(monkeypatch):
    """Replace sys.stdin with an in-memory stream holding the given text."""

    def _set(text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def _data_lines(output):
    return [line for line in output.split("\n") if line]


def test_main_no_path_reads_stdin_returns_zero(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    result = main([])

    assert result == 0


@pytest.mark.parametrize(
    "argv",
    [[], ["-"]],
    ids=["no-path", "dash-path"],
)
def test_main_stdin_source_output_is_nonempty(stdin_with, capsys, argv):
    stdin_with(SAMPLE_TEXT)

    main(argv)

    assert capsys.readouterr().out != ""


def test_main_dash_path_reads_stdin_returns_zero(stdin_with, capsys):
    stdin_with(SAMPLE_TEXT)

    result = main(["-"])

    assert result == 0


@pytest.mark.parametrize(
    "argv",
    [[], ["-"]],
    ids=["no-path", "dash-path"],
)
def test_main_stdin_output_ends_with_single_newline(stdin_with, capsys, argv):
    stdin_with(SAMPLE_TEXT)

    main(argv)
    out = capsys.readouterr().out

    assert out.endswith("\n") and not out.endswith("\n\n")


def test_main_case_sensitive_flag_separates_case_variants(stdin_with, capsys):
    stdin_with("Apple apple apple\n")

    main(["--case-sensitive"])
    words = [line.split("\t")[0] for line in _data_lines(capsys.readouterr().out)]

    assert set(words) == {"Apple", "apple"}


def test_main_top_option_limits_output_to_n_lines(stdin_with, capsys):
    stdin_with("alpha bravo charlie delta echo foxtrot golf hotel\n")

    main(["--top", "2"])
    lines = _data_lines(capsys.readouterr().out)

    assert len(lines) == 2


def test_main_min_len_option_excludes_shorter_words(stdin_with, capsys):
    stdin_with("a bb ccc dddd\n")

    main(["--min-len", "3"])
    words = {line.split("\t")[0] for line in _data_lines(capsys.readouterr().out)}

    assert words == {"ccc", "dddd"}
