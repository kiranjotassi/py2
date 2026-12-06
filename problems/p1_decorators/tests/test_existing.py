import pytest

from jobs.runner import fetch_rates, send_report

pytestmark = pytest.mark.guard


class FlakySource:
    def __init__(self, failures, rates):
        self.failures = failures
        self.rates = rates
        self.reads = 0

    def read(self):
        self.reads += 1
        if self.reads <= self.failures:
            raise ConnectionError("source unreachable")
        return self.rates


class RecordingMailer:
    def __init__(self):
        self.sent = []

    def send(self, report):
        self.sent.append(report)
        return len(self.sent)


def test_fetch_rates_returns_the_rates_and_logs_the_call():
    log = []
    assert fetch_rates(FlakySource(0, {"EUR": 1.1}), log) == {"EUR": 1.1}
    assert log == ["fetch_rates"]


def test_fetch_rates_retries_a_dropped_connection():
    source = FlakySource(2, {"EUR": 1.1})
    assert fetch_rates(source, []) == {"EUR": 1.1}
    assert source.reads == 3


def test_fetch_rates_gives_up_after_its_attempts():
    source = FlakySource(5, {"EUR": 1.1})
    with pytest.raises(ConnectionError):
        fetch_rates(source, [], attempts=2)
    assert source.reads == 2


def test_send_report_sends_and_logs_the_call():
    mailer = RecordingMailer()
    log = []
    assert send_report(mailer, "totals", log) == 1
    assert mailer.sent == ["totals"]
    assert log == ["send_report"]
