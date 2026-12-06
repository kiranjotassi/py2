from itertools import islice

import pytest

from logs.stream import batched, chain_sources, error_messages, only, parse, running_total


class Counting:
    """A source that counts how many of its items have been taken."""

    def __init__(self, items):
        self._items = list(items)
        self.pulled = 0

    def __iter__(self):
        for item in self._items:
            self.pulled += 1
            yield item


def test_parse_yields_level_and_message_pairs():
    lines = ["INFO boot", "ERROR disk full"]
    assert list(parse(lines)) == [("INFO", "boot"), ("ERROR", "disk full")]


def test_parse_skips_blank_lines():
    lines = ["", "INFO boot", "   ", "WARN slow\n"]
    assert list(parse(lines)) == [("INFO", "boot"), ("WARN", "slow")]


def test_parse_reads_nothing_until_asked_then_one_line_at_a_time():
    source = Counting(["INFO boot", "ERROR disk full", "WARN slow"])
    entries = iter(parse(source))
    assert source.pulled == 0
    assert next(entries) == ("INFO", "boot")
    assert source.pulled == 1


def test_only_keeps_one_level_and_reads_no_further_than_it_must():
    source = Counting([("INFO", "a"), ("ERROR", "b"), ("INFO", "c"), ("ERROR", "d")])
    errors = iter(only(source, "ERROR"))
    assert next(errors) == ("ERROR", "b")
    assert source.pulled == 2
    assert list(errors) == [("ERROR", "d")]


def test_batched_groups_items_and_keeps_a_short_last_batch():
    assert list(islice(batched(range(7), 3), 10)) == [[0, 1, 2], [3, 4, 5], [6]]


def test_batched_takes_one_batch_at_a_time():
    source = Counting(range(10))
    batches = iter(batched(source, 4))
    assert next(batches) == [0, 1, 2, 3]
    assert source.pulled == 4


def test_batched_rejects_a_size_below_one():
    with pytest.raises(ValueError):
        list(islice(batched([1, 2, 3], 0), 10))


def test_running_total_yields_each_partial_sum_as_it_goes():
    source = Counting([5, 3, 10])
    totals = iter(running_total(source))
    assert next(totals) == 5
    assert next(totals) == 8
    assert source.pulled == 2
    assert list(totals) == [18]


def test_chain_sources_leaves_later_sources_alone_until_needed():
    first = Counting([1, 2])
    second = Counting([3])
    items = iter(chain_sources(first, second))
    assert next(items) == 1
    assert second.pulled == 0
    assert list(items) == [2, 3]


def test_error_messages_stops_reading_once_enough_were_taken():
    source = Counting(
        ["INFO boot", "ERROR disk full", "", "ERROR net down", "INFO ok", "ERROR late"]
    )
    assert list(islice(error_messages(source), 2)) == ["disk full", "net down"]
    assert source.pulled == 4
