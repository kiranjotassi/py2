# P1 — Decorators

**Suggested time:** 15 minutes · **Worth:** 20 points

## Context

Every job in `jobs/runner.py` carries its own copy of the same retry loop and its own
bookkeeping line. The team wants that behavior written once and applied to any
function with a decorator. `jobs/decorators.py` holds placeholders for the two
decorators that will do it.

## Requirements

1. `counted` is used as `@counted`. The decorated function gains a `calls` attribute
   that starts at `0` and goes up by one every time the function is called, including
   calls that raise. Every decorated function keeps its own count.
2. `retry` is used as `@retry(attempts)` or `@retry(attempts, exceptions=(...))`.
   - The decorated function is called up to `attempts` times. The first call that
     succeeds ends the retrying and its result is returned.
   - Only the exception types listed in `exceptions` are retried. Without the
     argument, every `Exception` is retried. Any other exception leaves the function
     at once, with no further attempt.
   - When every attempt has failed, the exception raised by the last attempt is the
     one the caller sees.
   - `retry` raises `ValueError` straight away when `attempts` is less than `1`.
3. A function decorated with either decorator, or with both, behaves like the original
   for its caller: it accepts the same positional and keyword arguments, returns the
   same result, and keeps its own name and docstring.
4. Everything in `jobs/runner.py` must keep working, unchanged.

## Example

```python
@counted
@retry(3, exceptions=(ConnectionError,))
def fetch(url):
    """Download one page."""
    ...

fetch("https://example.com")   # tried up to three times
print(fetch.calls)             # 1
print(fetch.__name__)          # fetch
```

## Running the tests

From this folder: `python -m pytest`. `tests/test_requirements.py` is what scores;
`tests/test_existing.py` covers behavior that already works and must keep working.
