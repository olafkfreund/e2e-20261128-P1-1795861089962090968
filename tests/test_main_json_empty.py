# Criterion (AC#3): --json output ends with \n, empty TSV writes nothing,
# --top 0 succeeds. Verify --json emits a JSON array of {word,count} ending
# with newline (including '[]\n' when empty), and empty TSV writes nothing;
# --top 0 exits 0 with no rows.

import json

import pytest

from wordfreq.cli import main


def _run_cli(argv, capsys):
    """Run the CLI entry point and return (exit_code, stdout)."""
    try:
        result = main(argv)
    except SystemExit as exc:
        code = exc.code if exc.code is not None else 0
    else:
        code = result if result is not None else 0
    captured = capsys.readouterr()
    return code, captured.out


@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the cat the dog the\n", encoding="utf-8")
    return path


@pytest.fixture
def empty_file(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    return path


def test_main_json_output_ends_with_newline(text_file, capsys):
    _, out = _run_cli([str(text_file), "--json"], capsys)
    assert out.endswith("\n")


def test_main_json_output_is_array_of_word_count_objects(text_file, capsys):
    _, out = _run_cli([str(text_file), "--json"], capsys)
    data = json.loads(out)
    assert isinstance(data, list)
    assert all(set(item.keys()) == {"word", "count"} for item in data)


def test_main_json_output_counts_match_input(text_file, capsys):
    _, out = _run_cli([str(text_file), "--json"], capsys)
    data = json.loads(out)
    counts = {item["word"]: item["count"] for item in data}
    assert counts == {"the": 3, "cat": 1, "dog": 1}


def test_main_json_empty_input_prints_empty_array(empty_file, capsys):
    _, out = _run_cli([str(empty_file), "--json"], capsys)
    assert out == "[]\n"


def test_main_tsv_empty_input_writes_nothing(empty_file, capsys):
    _, out = _run_cli([str(empty_file)], capsys)
    assert out == ""


def test_main_top_zero_exits_zero(text_file, capsys):
    code, _ = _run_cli([str(text_file), "--top", "0"], capsys)
    assert code == 0


def test_main_top_zero_prints_no_rows(text_file, capsys):
    _, out = _run_cli([str(text_file), "--top", "0"], capsys)
    assert out.strip() == ""
