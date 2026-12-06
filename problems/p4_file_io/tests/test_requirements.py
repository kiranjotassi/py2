import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from exports.files import RowError, append_log, read_sales, write_summary

PROBLEM_DIR = Path(__file__).resolve().parents[1]


def write_csv(path, text):
    path.write_text(text, encoding="utf-8")
    return path


def test_read_sales_returns_region_and_whole_number_amount(tmp_path):
    path = write_csv(tmp_path / "sales.csv", "region,amount\nNorth,10\nSouth,5\nNorth,7\n")
    assert read_sales(path) == [("North", 10), ("South", 5), ("North", 7)]
    assert read_sales(str(path)) == [("North", 10), ("South", 5), ("North", 7)]


def test_read_sales_reads_names_outside_ascii(tmp_path):
    path = write_csv(tmp_path / "sales.csv", "region,amount\nKöln,3\nSão Paulo,8\n")
    assert read_sales(path) == [("Köln", 3), ("São Paulo", 8)]


def test_read_sales_reports_a_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_sales(tmp_path / "nowhere" / "sales.csv")


def test_row_error_is_a_value_error():
    assert issubclass(RowError, ValueError)


def test_an_amount_that_is_not_a_whole_number_reports_its_line(tmp_path):
    path = write_csv(tmp_path / "sales.csv", "region,amount\nNorth,10\nSouth,five\nWest,2\n")
    with pytest.raises(RowError) as caught:
        read_sales(path)
    assert caught.value.line_number == 3


def test_a_row_with_the_wrong_number_of_fields_reports_its_line(tmp_path):
    path = write_csv(tmp_path / "sales.csv", "region,amount\nNorth\nSouth,5\n")
    with pytest.raises(RowError) as caught:
        read_sales(path)
    assert caught.value.line_number == 2


def test_write_summary_totals_each_region_as_utf8_json(tmp_path):
    path = tmp_path / "summary.json"
    write_summary([("Köln", 3), ("North", 10), ("Köln", 4)], path)
    written = path.read_bytes()
    assert json.loads(written.decode("utf-8")) == {"Köln": 7, "North": 10}
    assert "Köln".encode("utf-8") in written


def test_write_summary_creates_missing_folders_and_replaces_old_content(tmp_path):
    path = tmp_path / "out" / "2026" / "summary.json"
    write_summary([("North", 10)], path)
    write_summary([("West", 4)], str(path))
    assert json.loads(path.read_text(encoding="utf-8")) == {"West": 4}


def test_append_log_adds_lines_and_keeps_the_earlier_ones(tmp_path):
    path = tmp_path / "logs" / "export.log"
    append_log(path, "first run")
    append_log(str(path), "zweiter Lauf: Köln")
    assert path.read_text(encoding="utf-8").splitlines() == ["first run", "zweiter Lauf: Köln"]


def test_reading_and_writing_do_not_depend_on_the_machine_default_encoding(tmp_path):
    source = write_csv(tmp_path / "sales.csv", "region,amount\nKöln,3\nKöln,4\n")
    target = tmp_path / "summary.json"
    log = tmp_path / "export.log"
    script = (
        "import sys\n"
        "from exports.files import append_log, read_sales, write_summary\n"
        "write_summary(read_sales(sys.argv[1]), sys.argv[2])\n"
        "append_log(sys.argv[3], 'K\\u00f6ln exported')\n"
    )
    environment = dict(os.environ, PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", LC_ALL="C")
    finished = subprocess.run(
        [sys.executable, "-c", script, str(source), str(target), str(log)],
        cwd=PROBLEM_DIR,
        env=environment,
        capture_output=True,
        timeout=60,
    )
    assert finished.returncode == 0, finished.stderr.decode("utf-8", "replace")
    assert json.loads(target.read_bytes().decode("utf-8")) == {"Köln": 7}
    assert log.read_bytes().decode("utf-8").splitlines() == ["Köln exported"]
