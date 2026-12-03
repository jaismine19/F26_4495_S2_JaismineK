"""Tests for the CSV batch import (app/utils/batch_import.py)."""
import sys
from datetime import date
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from app.utils import db  # noqa: E402
from app.utils.batch_import import import_batch, parse_batch_csv  # noqa: E402


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    """Point the db module at a throwaway file for every test."""
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "prototype.db")
    yield


GOOD_CSV = (
    "crime_type,incident_date,hour,neighbourhood,location,notes\n"
    "Theft from Vehicle,2026-01-15,2,Mount Pleasant,18XX MAIN ST,first note\n"
    "mischief,2026-01-16,,central business district,5XX GRANVILLE ST,\n"
    "Other Theft,2026-01-17,23,Kitsilano,24XX W 4TH AVE,\n"
)


class TestParseBatchCsv:
    def test_happy_path_normalizes_fields(self):
        rows, errors = parse_batch_csv(GOOD_CSV)
        assert errors == []
        assert len(rows) == 3
        # Case-insensitive crime type -> canonical spelling.
        assert rows[1]["crime_type"] == "Mischief"
        assert rows[1]["neighbourhood"] == "Central Business District"
        # Hour parsing.
        assert rows[0]["hour"] == 2
        assert rows[1]["hour"] is None
        assert rows[2]["hour"] == 23
        # Dates parsed to date objects.
        assert rows[0]["incident_date"] == date(2026, 1, 15)

    def test_missing_column_reports_error(self):
        rows, errors = parse_batch_csv("crime_type,incident_date\nx,2026-01-01\n")
        assert rows == []
        assert errors and "Missing column" in errors[0]["error"]

    def test_unrecognized_type_and_neighbourhood(self):
        content = (
            "crime_type,incident_date,hour,neighbourhood,location,notes\n"
            "Burglary,2026-01-15,2,Mount Pleasant,1XX ST,\n"
            "Theft from Vehicle,2026-01-16,2,Nowhere,1XX ST,\n"
        )
        rows, errors = parse_batch_csv(content)
        assert rows == []
        assert any("crime type" in e["error"] for e in errors)
        assert any("neighbourhood" in e["error"] for e in errors)

    def test_bad_date_and_bad_hour(self):
        content = (
            "crime_type,incident_date,hour,neighbourhood,location,notes\n"
            "Mischief,not-a-date,2,Mount Pleasant,1XX ST,\n"
            "Mischief,2026-01-15,99,Mount Pleasant,1XX ST,\n"
            "Mischief,2026-01-15,abc,Mount Pleasant,1XX ST,\n"
        )
        rows, errors = parse_batch_csv(content)
        assert rows == []
        assert len(errors) == 3

    def test_row_cap(self):
        lines = ["crime_type,incident_date,hour,neighbourhood,location,notes"]
        for i in range(600):
            lines.append(f"Mischief,2026-01-15,2,Mount Pleasant,{i} ST,")
        rows, errors = parse_batch_csv("\n".join(lines))
        assert len(rows) + len(errors) <= 500 + 1
        assert any("Too many rows" in e["error"] for e in errors)

    def test_empty_file(self):
        rows, errors = parse_batch_csv("")
        assert rows == []
        assert errors


class TestImportBatch:
    def test_valid_rows_inserted_with_source_tag(self):
        rows, _ = parse_batch_csv(GOOD_CSV)
        result = import_batch(rows, "entry", "Data Entry")
        assert result["added"] == 3
        assert len(result["ids"]) == 3
        assert result["rejected"] == []
        stored = db.fetch_incidents(limit=None)
        assert len(stored) == 3
        assert all(r["source"] == "user" for r in stored)
        assert all(r["created_by"] == "entry" for r in stored)

    def test_invalid_rows_rejected_with_reasons(self):
        rows, _ = parse_batch_csv(GOOD_CSV)
        rows.append({
            "_row": 99,
            "crime_type": "Mischief",
            "incident_date": date(1990, 1, 1),  # before 2003
            "hour": 2,
            "neighbourhood": "Mount Pleasant",
            "location": "",
            "notes": "",
        })
        result = import_batch(rows, "entry", "Data Entry")
        assert result["added"] == 3
        assert len(result["rejected"]) == 1
        assert result["rejected"][0]["row"] == 99

    def test_notes_are_sanitized(self):
        rows, _ = parse_batch_csv(
            "crime_type,incident_date,hour,neighbourhood,location,notes\n"
            "Mischief,2026-01-15,2,Mount Pleasant,1XX ST,<script>alert(1)</script> hi\n"
        )
        result = import_batch(rows, "entry", "Data Entry")
        assert result["added"] == 1
        stored = db.fetch_incidents(limit=None)[0]
        assert "<script>" not in stored["notes"]
        assert "hi" in stored["notes"]

    def test_empty_rows_nothing_added(self):
        result = import_batch([], "entry", "Data Entry")
        assert result == {"added": 0, "ids": [], "rejected": []}


class TestInsertIncidents:
    def test_bulk_insert_returns_consecutive_ids(self):
        records = [
            {
                "crime_type": "Mischief",
                "incident_date": date(2026, 2, 1),
                "hour": 5,
                "neighbourhood": "Kitsilano",
                "location": "1XX ST",
                "notes": "",
            },
            {
                "crime_type": "Other Theft",
                "incident_date": date(2026, 2, 2),
                "hour": None,
                "neighbourhood": "West End",
                "location": "2XX ST",
                "notes": "",
            },
        ]
        ids = db.insert_incidents(records, "entry", "Data Entry")
        assert len(ids) == 2
        assert ids[1] == ids[0] + 1
        assert len(db.fetch_incidents(limit=None)) == 2

    def test_bulk_insert_empty_is_noop(self):
        assert db.insert_incidents([], "entry") == []
        assert db.count_incidents() == 0
