"""Batch import for the prototype incident-entry feature.

A CSV upload goes through the SAME security path as the single-entry form:
- allow-list matching for crime type and neighbourhood (case-insensitive on
  input, stored in the canonical spelling)
- date range checks (2003 onwards, no future dates), hour-of-day checks
- text sanitization (length limits, HTML/script stripping) on location/notes
- parameterized SQL insert and the audit log

Invalid rows are rejected individually with row numbers and reasons; valid
rows are inserted in one transaction and reported.
"""
import csv
import io
from datetime import date

from app.utils import db
from app.utils.validation import (
    ALLOWED_CRIME_TYPES,
    ALLOWED_NEIGHBOURHOODS,
    validate_incident_record,
    validate_notes,
)

MAX_ROWS = 500
MAX_FILE_CHARS = 500_000

CANONICAL_TYPE = {t.lower(): t for t in ALLOWED_CRIME_TYPES}
CANONICAL_HOOD = {n.lower(): n for n in ALLOWED_NEIGHBOURHOODS}

TEMPLATE_CSV = (
    "crime_type,incident_date,hour,neighbourhood,location,notes\n"
    "Theft from Vehicle,2026-01-15,2,Mount Pleasant,18XX MAIN ST,optional note\n"
    "Mischief,2026-01-16,,Central Business District,5XX GRANVILLE ST,\n"
    "Other Theft,2026-01-17,23,Kitsilano,24XX W 4TH AVE,\n"
)


def parse_batch_csv(content: str) -> tuple[list[dict], list[dict]]:
    """Parse CSV text into validated-shape rows.

    Returns (rows, errors). Each row is a dict with the form's keys plus a
    "_row" line number for reporting. Errors are {"row": n, "error": msg}.
    Structural problems (missing columns, too many rows) come back as
    row-0 errors.
    """
    rows: list[dict] = []
    errors: list[dict] = []

    if len(content) > MAX_FILE_CHARS:
        return [], [{"row": 0, "error": "File is too large for a batch import."}]

    reader = csv.DictReader(io.StringIO(content))
    if reader.fieldnames is None:
        return [], [{"row": 0, "error": "The file appears to be empty."}]

    headers = {h.strip().lower(): h for h in reader.fieldnames}
    required = ["crime_type", "incident_date", "neighbourhood", "location"]
    missing = [name for name in required if name not in headers]
    if missing:
        return [], [{
            "row": 0,
            "error": f"Missing column(s): {', '.join(missing)}. "
                     "Download the template to see the expected columns.",
        }]

    def get(raw: dict, key: str) -> str:
        return (raw.get(headers.get(key, "")) or "").strip()

    for line_no, raw in enumerate(reader, start=2):  # line 1 is the header
        if len(rows) + len(errors) >= MAX_ROWS:
            errors.append({
                "row": line_no,
                "error": f"Too many rows - a batch can hold at most {MAX_ROWS}.",
            })
            break

        crime_raw = get(raw, "crime_type")
        crime_type = CANONICAL_TYPE.get(crime_raw.lower())
        if crime_type is None:
            errors.append({
                "row": line_no,
                "error": f"Unrecognized crime type: '{crime_raw or '(empty)'}'.",
            })
            continue

        hood_raw = get(raw, "neighbourhood")
        neighbourhood = CANONICAL_HOOD.get(hood_raw.lower())
        if neighbourhood is None:
            errors.append({
                "row": line_no,
                "error": f"Unrecognized neighbourhood: '{hood_raw or '(empty)'}'.",
            })
            continue

        date_raw = get(raw, "incident_date")
        try:
            incident_date = date.fromisoformat(date_raw)
        except ValueError:
            errors.append({
                "row": line_no,
                "error": f"Invalid date: '{date_raw or '(empty)'}' (use YYYY-MM-DD).",
            })
            continue

        hour_raw = get(raw, "hour")
        if hour_raw == "":
            hour = None
        else:
            try:
                hour = int(hour_raw)
            except ValueError:
                errors.append({
                    "row": line_no,
                    "error": f"Invalid hour: '{hour_raw}' (use 0-23 or leave empty).",
                })
                continue
            if hour < 0 or hour > 23:
                errors.append({
                    "row": line_no,
                    "error": f"Hour out of range: '{hour_raw}' (use 0-23).",
                })
                continue

        rows.append({
            "_row": line_no,
            "crime_type": crime_type,
            "incident_date": incident_date,
            "hour": hour,
            "neighbourhood": neighbourhood,
            "location": get(raw, "location"),
            "notes": get(raw, "notes"),
        })

    return rows, errors


def import_batch(rows: list[dict], created_by: str, created_role: str) -> dict:
    """Validate and insert parsed rows; report added ids and rejections.

    Returns {"added": n, "ids": [...], "rejected": [{"row": n, "error": msg}]}.
    """
    to_insert: list[dict] = []
    rejected: list[dict] = []
    for row in rows:
        record = {key: row[key] for key in (
            "crime_type", "incident_date", "hour",
            "neighbourhood", "location", "notes")}
        is_valid, field_errors = validate_incident_record(record)
        if not is_valid:
            rejected.append({
                "row": row["_row"],
                "error": "; ".join(
                    f"{field}: {message}"
                    for field, message in field_errors.items()
                ),
            })
            continue
        record["notes"] = validate_notes(record["notes"])
        to_insert.append(record)

    if not to_insert:
        return {"added": 0, "ids": [], "rejected": rejected}

    new_ids = db.insert_incidents(to_insert, created_by, created_role)
    return {"added": len(new_ids), "ids": new_ids, "rejected": rejected}
