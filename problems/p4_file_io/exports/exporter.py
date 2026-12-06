"""Sales summary export.

Reads sales.csv from the current folder and writes summary.json next to it.
The file names are fixed, and the files are opened wherever they are needed.
"""
import csv
import json

DATA_FILE = "sales.csv"
SUMMARY_FILE = "summary.json"


def export_summary():
    rows = list(csv.reader(open(DATA_FILE)))[1:]
    totals = {}
    for region, amount in rows:
        totals[region] = totals.get(region, 0) + int(amount)
    json.dump(totals, open(SUMMARY_FILE, "w"))
    return len(rows)
