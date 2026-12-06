# P2 — Generators

**Suggested time:** 20 minutes · **Worth:** 20 points

## Context

`logs/reader.py` reads a whole log and builds a full list at every step. That was fine
for small files; the logs are now too large to hold in memory, and most callers only
want the first few results. `logs/stream.py` holds placeholders for streaming
versions. A log line looks like `ERROR disk full`: a level, one space, then the
message.

## Requirements

Every function below hands its results back one at a time. It takes nothing from its
input until a result is asked for, and then takes only as much input as it needs to
produce that one result. The tests measure this by counting what was taken.

1. `parse(lines)` produces a `(level, message)` tuple for each line. Lines that are
   empty or only whitespace are left out, and whitespace around a line is ignored.
2. `only(entries, level)` produces the `(level, message)` tuples whose level is `level`.
3. `batched(items, size)` produces lists of `size` items each. The last list holds
   whatever is left over and may be shorter. A `size` below `1` raises `ValueError`.
4. `running_total(numbers)` produces the sum so far after each number: `5, 3, 10`
   becomes `5, 8, 18`.
5. `chain_sources(*sources)` produces every item of the first source, then every item
   of the second, and so on. A later source is not touched until the ones before it
   are finished.
6. `error_messages(lines)` produces just the message of every `ERROR` line, in order.
7. Everything in `logs/reader.py` must keep working, unchanged.

## Example

```python
lines = ["INFO boot", "ERROR disk full", "", "ERROR net down"]

for message in error_messages(lines):
    print(message)        # disk full, then net down

for batch in batched(range(5), 2):
    print(batch)          # [0, 1], then [2, 3], then [4]
```

## Running the tests

From this folder: `python -m pytest`. `tests/test_requirements.py` is what scores;
`tests/test_existing.py` covers behavior that already works and must keep working.
