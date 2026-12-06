"""Log reader.

Every function reads all of its input and builds a full list before it returns.
A line looks like "ERROR disk full": a level, one space, then the message.
"""


def read_entries(lines):
    entries = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        level, _, message = line.partition(" ")
        entries.append({"level": level, "message": message})
    return entries


def errors_only(lines):
    errors = []
    for entry in read_entries(lines):
        if entry["level"] == "ERROR":
            errors.append(entry["message"])
    return errors


def count_by_level(lines):
    counts = {}
    for entry in read_entries(lines):
        counts[entry["level"]] = counts.get(entry["level"], 0) + 1
    return counts
