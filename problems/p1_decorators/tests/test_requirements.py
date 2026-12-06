import pytest

from jobs.decorators import counted, retry


class Flaky:
    """Fails with the given errors, one per call, then returns `result`."""

    def __init__(self, errors, result="done"):
        self.errors = list(errors)
        self.result = result
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        return self.result


def test_counted_starts_at_zero_and_counts_each_call():
    @counted
    def ping():
        return "pong"

    assert ping.calls == 0
    ping()
    ping()
    assert ping.calls == 2


def test_counted_passes_arguments_and_the_return_value_through():
    @counted
    def area(width, height, scale=1):
        return width * height * scale

    assert area(2, 3) == 6
    assert area(2, height=5, scale=10) == 100


def test_counted_keeps_the_name_and_docstring():
    @counted
    def refresh_cache():
        """Rebuild the cache."""

    assert refresh_cache.__name__ == "refresh_cache"
    assert refresh_cache.__doc__ == "Rebuild the cache."


def test_counted_counts_a_call_that_raises():
    @counted
    def explode():
        raise KeyError("missing")

    with pytest.raises(KeyError):
        explode()
    assert explode.calls == 1


def test_each_counted_function_has_its_own_count():
    @counted
    def first():
        return 1

    @counted
    def second():
        return 2

    first()
    first()
    second()
    assert (first.calls, second.calls) == (2, 1)


def test_retry_returns_the_first_success():
    flaky = Flaky([ConnectionError("one"), ConnectionError("two")], result="rates")

    @retry(3)
    def job():
        return flaky()

    assert job() == "rates"
    assert flaky.calls == 3


def test_retry_raises_the_last_error_when_attempts_run_out():
    errors = [ConnectionError("one"), ConnectionError("two"), ConnectionError("three")]
    flaky = Flaky(errors)

    @retry(2)
    def job():
        return flaky()

    with pytest.raises(ConnectionError) as caught:
        job()
    assert caught.value is errors[1]
    assert flaky.calls == 2


def test_retry_lets_an_unlisted_exception_through_at_once():
    flaky = Flaky([KeyError("missing"), ConnectionError("one")])

    @retry(3, exceptions=(ConnectionError, TimeoutError))
    def job():
        return flaky()

    with pytest.raises(KeyError):
        job()
    assert flaky.calls == 1


def test_retry_rejects_fewer_than_one_attempt():
    with pytest.raises(ValueError):
        retry(0)


def test_counted_and_retry_stack():
    flaky = Flaky([ConnectionError("one")], result="sent")

    @counted
    @retry(3)
    def send_report(report, urgent=False):
        """Send one report."""
        return (flaky(), report, urgent)

    assert send_report("totals", urgent=True) == ("sent", "totals", True)
    assert send_report.calls == 1
    assert flaky.calls == 2
    assert send_report.__name__ == "send_report"
    assert send_report.__doc__ == "Send one report."
