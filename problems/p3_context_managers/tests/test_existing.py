import pytest

from store.connection import Connection
from store.orders import archive_order, save_order

pytestmark = pytest.mark.guard


def test_connection_records_what_it_was_asked():
    connection = Connection()
    connection.begin()
    connection.execute("SELECT 1")
    connection.commit()
    assert connection.events == ["begin", "execute:SELECT 1", "commit"]


def test_save_order_commits_both_statements():
    connection = Connection()
    save_order(connection, 7)
    assert connection.events == [
        "begin",
        "execute:INSERT order 7",
        "execute:INSERT audit 7",
        "commit",
    ]


def test_save_order_rolls_back_and_reports_a_failure():
    connection = Connection(fail_on="audit")
    with pytest.raises(OSError):
        save_order(connection, 7)
    assert connection.events == ["begin", "execute:INSERT order 7", "rollback"]


def test_archive_order_copies_then_deletes():
    connection = Connection()
    archive_order(connection, 7)
    assert connection.events == [
        "begin",
        "execute:COPY order 7",
        "execute:DELETE order 7",
        "commit",
    ]
