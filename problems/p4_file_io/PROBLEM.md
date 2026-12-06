# P4 — File I/O

**Suggested time:** 20 minutes · **Worth:** 20 points

## Context

`exports/exporter.py` turns a sales file into a summary, but only for two fixed file
names in the current folder, only for plain English text, and with no useful message
when the data is bad. The team wants file helpers that work on any path and any
language. `exports/files.py` holds placeholders for them. A sales file is CSV text
with a header line, `region,amount`, followed by one sale per line.

## Requirements

Every `path` argument may be a `pathlib.Path` or a plain string. Every file is read
and written as UTF-8, whatever the default of the machine the code runs on.

1. `read_sales(path)` returns the sales as a list of `(region, amount)` tuples, in
   file order, with `amount` as an `int`. The header line is not part of the result.
   - A file that does not exist raises `FileNotFoundError`.
   - A line that does not have exactly two fields, or whose amount is not a whole
     number, raises `RowError`.
2. `RowError` is a kind of `ValueError`. It has a `line_number` attribute: the number
   of the offending line in the file, counting the header as line 1.
3. `write_summary(rows, path)` takes `(region, amount)` pairs and writes one JSON
   object mapping each region to the total of its amounts.
   - Region names appear in the file as they are written (`Köln`, not an escaped
     form).
   - Folders in `path` that do not exist yet are created.
   - A file already at `path` is replaced.
4. `append_log(path, message)` adds `message` as one new line at the end of the file
   at `path`. Lines already in the file are kept. The file, and any missing folders,
   are created when they do not exist yet.
5. Everything in `exports/exporter.py` must keep working, unchanged.

## Example

```python
rows = read_sales("data/sales.csv")           # [('Köln', 3), ('North', 10), ('Köln', 4)]
write_summary(rows, "out/2026/summary.json")  # {"Köln": 7, "North": 10}
append_log("out/export.log", "3 rows exported")
```

## Running the tests

From this folder: `python -m pytest`. `tests/test_requirements.py` is what scores;
`tests/test_existing.py` covers behavior that already works and must keep working.
