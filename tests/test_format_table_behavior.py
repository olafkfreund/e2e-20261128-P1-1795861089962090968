# AC#2: format_table formats rows as word\tcount lines separated by \n, '' for empty
#
# Criterion: format_table joins word\tcount lines with \n without a trailing
# newline, and returns '' for empty input.

import pytest

from wordfreq.cli import format_table


def test_format_table_multiple_rows_joined_with_newline_and_tab_separated():
    rows = [("apple", 3), ("banana", 1)]

    result = format_table(rows)

    assert result == "apple\t3\nbanana\t1"


def test_format_table_output_has_no_trailing_newline():
    rows = [("apple", 3), ("banana", 1)]

    result = format_table(rows)

    assert not result.endswith("\n")


def test_format_table_empty_input_returns_empty_string():
    result = format_table([])

    assert result == ""


@pytest.mark.parametrize(
    "rows,expected",
    [
        ([("the", 42)], "the\t42"),
        ([("a", 1), ("b", 2), ("c", 3)], "a\t1\nb\t2\nc\t3"),
    ],
    ids=["single_row", "three_rows"],
)
def test_format_table_rows_formatted_as_word_tab_count(rows, expected):
    result = format_table(rows)

    assert result == expected
