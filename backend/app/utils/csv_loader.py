import csv
import io
from typing import Any


def parse_csv_content(content: bytes, delimiter: str = ",") -> list[dict[str, str]]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        return []

    rows: list[dict[str, str]] = []
    for row in reader:
        normalized = {
            (key or "").strip().lower(): (value or "").strip()
            for key, value in row.items()
        }
        if any(normalized.values()):
            rows.append(normalized)
    return rows


def get_row_value(row: dict[str, str], *keys: str) -> str:
    for key in keys:
        value = row.get(key.lower())
        if value:
            return value
    return ""
