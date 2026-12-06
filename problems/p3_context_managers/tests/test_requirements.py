import pytest

from store.connection import Connection
from store.managers import Transaction, ignoring, temporary_item


def test_transaction_begins_and_commits_when_the_block_succeeds():
    connection = Connection()
    with Transaction(connection):
        connection.execute("INSERT 1")
    assert connection.events == ["begin", "execute:INSERT 1", "commit"]


def test_transaction_hands_the_connection_to_the_block():
    connection = Connection()
    with Transaction(connection) as handed:
        assert handed is connection
    assert connection.events == ["begin", "commit"]


def test_transaction_rolls_back_when_the_block_raises():
    connection = Connection()
    with pytest.raises(ValueError):
        with Transaction(connection):
            connection.execute("INSERT 1")
            raise ValueError("bad order")
    assert connection.events == ["begin", "execute:INSERT 1", "rollback"]


def test_transaction_lets_the_original_exception_out():
    connection = Connection()
    error = ValueError("bad order")
    with pytest.raises(ValueError) as caught:
        with Transaction(connection):
            raise error
    assert caught.value is error
    assert "commit" not in connection.events


def test_temporary_item_sets_a_value_and_puts_the_old_one_back():
    settings = {"mode": "live", "region": "eu"}
    with temporary_item(settings, "mode", "test") as previous:
        assert settings == {"mode": "test", "region": "eu"}
        assert previous == "live"
    assert settings == {"mode": "live", "region": "eu"}


def test_temporary_item_removes_a_key_that_was_not_there_before():
    settings = {"region": "eu"}
    with temporary_item(settings, "mode", "test") as previous:
        assert settings["mode"] == "test"
        assert previous is None
    assert settings == {"region": "eu"}


def test_temporary_item_puts_the_old_value_back_when_the_block_raises():
    settings = {"mode": "live"}
    with pytest.raises(ValueError):
        with temporary_item(settings, "mode", "test"):
            raise ValueError("bad order")
    assert settings == {"mode": "live"}


def test_ignoring_swallows_listed_exceptions_and_their_subclasses():
    reached = []
    with ignoring(LookupError, TimeoutError):
        raise KeyError("missing")
    reached.append("after first block")
    with ignoring(LookupError, TimeoutError):
        reached.append("inside second block")
    assert reached == ["after first block", "inside second block"]


def test_ignoring_lets_other_exceptions_out():
    with pytest.raises(ValueError):
        with ignoring(LookupError):
            raise ValueError("bad order")
