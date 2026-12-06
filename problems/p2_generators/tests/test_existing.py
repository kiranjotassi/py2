import pytest

from logs.reader import count_by_level, errors_only, read_entries

pytestmark = pytest.mark.guard

LINES = ["INFO boot", "ERROR disk full", "", "WARN slow", "ERROR net down"]


def test_read_entries_returns_a_list_of_level_and_message():
    assert read_entries(LINES)[:2] == [
        {"level": "INFO", "message": "boot"},
        {"level": "ERROR", "message": "disk full"},
    ]


def test_errors_only_returns_the_error_messages():
    assert errors_only(LINES) == ["disk full", "net down"]


def test_count_by_level_counts_every_level():
    assert count_by_level(LINES) == {"INFO": 1, "ERROR": 2, "WARN": 1}
