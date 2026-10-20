"""Read the kit's CSV files.

Every input of the experiment is a CSV table. A table that lists many things has one row per thing
(patients/profiles.csv, runs/models.csv); a table that describes one thing has one row per field
(scenarios/<id>/scenario.csv, runs/<run>.csv). A column called note is for people and is never read.
Excel in a German locale saves CSV with semicolons instead of commas, so either separator works.
"""
from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Sequence


def read_rows(path: Path, columns: Sequence[str] | None = None) -> list[dict[str, str]]:
    """Every non-blank row as a dict of stripped text. With columns, the table must have exactly these
    columns (and optionally a note)."""
    path = Path(path)
    text = path.read_text(encoding="utf-8-sig")
    header = text.split("\n", 1)[0]
    reader = csv.DictReader(io.StringIO(text), delimiter=";" if header.count(";") > header.count(",") else ",")
    found = [name.strip() for name in reader.fieldnames or []]
    if columns is not None and sorted(set(found) - {"note"}) != sorted(columns):
        raise ValueError(f"{path}: expected the columns {', '.join(columns)}, found {', '.join(found)}")
    rows = []
    for row in reader:
        if None in row:
            raise ValueError(f"{path}: line {reader.line_num} has more cells than the header")
        cells = {name.strip(): (value or "").strip() for name, value in row.items()}
        if any(cells.values()):
            rows.append(cells)
    return rows


def read_fields(path: Path, key: str = "field") -> dict[str, str]:
    """A table with one row per field (columns key and value) as a dict."""
    fields: dict[str, str] = {}
    for row in read_rows(path, (key, "value")):
        if row[key] in fields:
            raise ValueError(f"{path}: {row[key]!r} appears twice")
        fields[row[key]] = row["value"]
    return fields
