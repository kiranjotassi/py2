"""Nightly jobs.

Each job carries its own copy of the retry loop and writes its own line to the
call log.
"""


def fetch_rates(source, log, attempts=3):
    """Read exchange rates from a source, retrying when the connection drops."""
    log.append("fetch_rates")
    last_error = None
    for _ in range(attempts):
        try:
            return source.read()
        except ConnectionError as error:
            last_error = error
    raise last_error


def send_report(mailer, report, log, attempts=3):
    """Send a report through a mailer, retrying when the connection drops."""
    log.append("send_report")
    last_error = None
    for _ in range(attempts):
        try:
            return mailer.send(report)
        except ConnectionError as error:
            last_error = error
    raise last_error
