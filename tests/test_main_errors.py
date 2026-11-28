# Criterion (AC#3): main returns 2 with non-empty stderr on invalid arguments
# or missing files. Covers negative --top, --min-len 0, non-integer args,
# unknown flags and missing files.

import pytest

from wordfreq.cli import main


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--top", "-1", "input.txt"], id="negative-top"),
        pytest.param(["--min-len", "0", "input.txt"], id="min-len-zero"),
        pytest.param(["--top", "abc", "input.txt"], id="non-integer-top"),
        pytest.param(["--min-len", "xyz", "input.txt"], id="non-integer-min-len"),
        pytest.param(["--bogus-flag", "input.txt"], id="unknown-flag"),
    ],
)
def test_main_invalid_argument_returns_2_with_stderr(argv, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "input.txt").write_text("hello world hello\n", encoding="utf-8")

    result = main(argv)
    captured = capsys.readouterr()

    assert result == 2
    assert captured.err.strip() != ""


def test_main_missing_file_returns_2_with_stderr(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"

    result = main([str(missing)])
    captured = capsys.readouterr()

    assert result == 2
    assert captured.err.strip() != ""
