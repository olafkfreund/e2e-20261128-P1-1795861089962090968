# AC#4: pytest -q passes across tests/test_wordfreq.py (deterministic behaviour)
#
# Subtask suite-wordfreq-end-to-end-sample: an end-to-end deterministic run
# through main with a file path yields identical output for tie-breaking input
# across repeated runs.
import pytest

from wordfreq.cli import main

# Several words share the same frequency, so tie-breaking decides the order.
TIE_TEXT = "pear apple banana apple pear banana cherry\n"


@pytest.fixture
def tie_file(tmp_path):
    path = tmp_path / "ties.txt"
    path.write_text(TIE_TEXT, encoding="utf-8")
    return path


def _run_main_with_path(path, capsys):
    main([str(path)])
    return capsys.readouterr().out


def test_main_file_path_tie_input_produces_output(tie_file, capsys):
    output = _run_main_with_path(tie_file, capsys)
    assert output != ""


def test_main_file_path_repeated_runs_identical_output(tie_file, capsys):
    outputs = [_run_main_with_path(tie_file, capsys) for _ in range(3)]
    assert outputs[0] == outputs[1] == outputs[2]
