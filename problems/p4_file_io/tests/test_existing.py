import json

import pytest

from exports.exporter import export_summary

pytestmark = pytest.mark.guard


def write_sales(folder, text):
    (folder / "sales.csv").write_text(text, encoding="utf-8")


def read_summary(folder):
    return json.loads((folder / "summary.json").read_text(encoding="utf-8"))


def test_export_summary_totals_each_region(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write_sales(tmp_path, "region,amount\nNorth,10\nSouth,5\nNorth,7\n")
    export_summary()
    assert read_summary(tmp_path) == {"North": 17, "South": 5}


def test_export_summary_returns_the_number_of_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write_sales(tmp_path, "region,amount\nNorth,10\nSouth,5\nNorth,7\n")
    assert export_summary() == 3


def test_export_summary_replaces_an_earlier_summary(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write_sales(tmp_path, "region,amount\nNorth,10\n")
    export_summary()
    write_sales(tmp_path, "region,amount\nWest,4\n")
    export_summary()
    assert read_summary(tmp_path) == {"West": 4}
