# AC#1: count_words extracts tokens, lowercases, filters by min_len, sorts by (-count, word)
#
# Criterion (from subtask rationale):
#   count_words extracts [A-Za-z0-9]+ tokens, lowercases by default, preserves
#   case with ignore_case=False, filters by min_len, sorts by (-count, word)
#   and applies top.

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_splits_on_punctuation():
    text = "hello, world! foo-bar_baz 42"

    result = count_words(text, min_len=1, top=None)

    assert result == [
        ("42", 1),
        ("bar", 1),
        ("baz", 1),
        ("foo", 1),
        ("hello", 1),
        ("world", 1),
    ]


def test_count_words_lowercases_by_default_merges_case_variants():
    text = "Hello HELLO hello"

    result = count_words(text)

    assert result == [("hello", 3)]


def test_count_words_preserves_case_when_ignore_case_false():
    text = "Hello HELLO hello"

    result = count_words(text, ignore_case=False)

    assert result == [("HELLO", 1), ("Hello", 1), ("hello", 1)]


def test_count_words_filters_tokens_shorter_than_min_len():
    text = "a bb ccc bb ccc ccc"

    result = count_words(text, min_len=2)

    assert result == [("ccc", 3), ("bb", 2)]


def test_count_words_sorts_by_descending_count_then_word():
    text = "pear apple pear banana apple cherry"

    result = count_words(text)

    assert result == [("apple", 2), ("pear", 2), ("banana", 1), ("cherry", 1)]


def test_count_words_applies_top_after_sorting():
    text = "pear apple pear banana apple cherry"

    result = count_words(text, top=2)

    assert result == [("apple", 2), ("pear", 2)]
