#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

VALID_X = {"X1", "X2", "X3", "X4"}
VALID_Y = {"Y1", "Y2", "Y3", "Y4"}
VALID_PLATFORMS = {"Telegram", "Habr"}
REQUIRED = ["id", "company", "platform", "publication_date", "x_code", "y_code", "cell_code"]


def main(path: str) -> int:
    p = Path(path)
    if not p.exists():
        print(f"ERROR: file not found: {p}")
        return 2
    errors = []
    with p.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            print(f"ERROR: missing columns: {missing}")
            return 2
        for i, row in enumerate(reader, start=2):
            x = row.get("x_code", "").strip()
            y = row.get("y_code", "").strip()
            cell = row.get("cell_code", "").strip()
            platform = row.get("platform", "").strip()
            if x and x not in VALID_X:
                errors.append((i, "x_code", x))
            if y and y not in VALID_Y:
                errors.append((i, "y_code", y))
            if cell and cell != x + y:
                errors.append((i, "cell_code", f"{cell} != {x+y}"))
            if platform and platform not in VALID_PLATFORMS:
                errors.append((i, "platform", platform))
    if errors:
        print("Validation errors:")
        for e in errors[:50]:
            print(e)
        if len(errors) > 50:
            print(f"... and {len(errors)-50} more")
        return 1
    print("OK: corpus file passed validation")
    return 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: validate_corpus.py path/to/corpus.csv")
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
