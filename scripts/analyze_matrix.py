#!/usr/bin/env python3
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    from scipy.stats import chi2_contingency
except Exception:
    chi2_contingency = None

CODES = [f"X{x}Y{y}" for x in range(1, 5) for y in range(1, 5)]


def cramers_v(table):
    if chi2_contingency is None:
        return None, None
    chi2, p, dof, expected = chi2_contingency(table)
    n = sum(sum(row) for row in table)
    r = len(table)
    k = len(table[0]) if table else 0
    denom = n * (min(r - 1, k - 1))
    v = math.sqrt(chi2 / denom) if denom else 0.0
    return v, p


def simpson(counts):
    total = sum(counts)
    if total == 0:
        return 0.0
    return 1.0 - sum((c / total) ** 2 for c in counts)


def load_rows(path):
    with Path(path).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def summarize(rows):
    by_company = defaultdict(Counter)
    by_company_platform = defaultdict(Counter)
    for row in rows:
        company = row["company"]
        platform = row["platform"]
        cell = row["cell_code"]
        by_company[company][cell] += 1
        by_company_platform[(company, platform)][cell] += 1
    print("Cell distribution by company")
    for company, counts in by_company.items():
        print(company, dict(counts))
        print("Simpson:", round(simpson([counts[c] for c in CODES]), 3))


def main(path):
    rows = load_rows(path)
    if not rows:
        print("No rows in corpus. Use data/templates/corpus_template.csv as a schema and fill it with coded texts.")
        return 0
    summarize(rows)
    return 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: analyze_matrix.py path/to/corpus.csv")
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
