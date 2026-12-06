# P3 — Context managers

**Suggested time:** 15 minutes · **Worth:** 20 points

## Context

Every function in `store/orders.py` opens a transaction, does its work, and then
cleans up by hand, with the same lines repeated each time. The team wants setup and
cleanup written once and used through `with` blocks. `store/managers.py` holds
placeholders for three helpers. `store/connection.py` is a stand-in connection that
records what it was asked to do.

## Requirements

1. `Transaction(connection)` is used as `with Transaction(connection) as handed:`.
   - Entering the block calls `connection.begin()`, and `handed` is that same
     connection.
   - When the block finishes normally, `connection.commit()` is called.
   - When the block raises, `connection.rollback()` is called instead and the caller
     still sees the original exception.
2. `temporary_item(mapping, key, value)` is used as
   `with temporary_item(mapping, key, value) as previous:`.
   - Inside the block, `mapping[key]` is `value`. `previous` is what the key held
     before, or `None` when the key was not there.
   - After the block, the key holds what it held before. A key that was not there
     before is removed again.
   - This holds when the block raises, too, and the exception still reaches the
     caller.
3. `ignoring(*exception_types)` is used as `with ignoring(KeyError, TimeoutError):`.
   An exception raised in the block that is one of the listed types, or a subclass of
   one, ends the block quietly and the program carries on after it. Any other
   exception reaches the caller.
4. Everything in `store/orders.py` and `store/connection.py` must keep working,
   unchanged.

## Example

```python
settings = {"mode": "live"}

with temporary_item(settings, "mode", "test") as previous:
    print(settings["mode"], previous)   # test live

print(settings["mode"])                 # live

with ignoring(KeyError):
    settings["missing"]                 # raises KeyError; the block ends quietly
print("still running")
```

## Running the tests

From this folder: `python -m pytest`. `tests/test_requirements.py` is what scores;
`tests/test_existing.py` covers behavior that already works and must keep working.
