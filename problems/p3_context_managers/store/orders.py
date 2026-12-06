"""Order storage.

Each function opens a transaction, does its work, and cleans up by hand.
"""


def save_order(connection, order_id):
    connection.begin()
    try:
        connection.execute(f"INSERT order {order_id}")
        connection.execute(f"INSERT audit {order_id}")
    except Exception:
        connection.rollback()
        raise
    connection.commit()


def archive_order(connection, order_id):
    connection.begin()
    try:
        connection.execute(f"COPY order {order_id}")
        connection.execute(f"DELETE order {order_id}")
    except Exception:
        connection.rollback()
        raise
    connection.commit()
