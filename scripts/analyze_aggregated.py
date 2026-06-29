#!/usr/bin/env python3
import csv
import math
from pathlib import Path

try:
    from scipy.stats import chi2_contingency
except Exception:
    chi2_contingency = None

ROOT = Path(__file__).resolve().parents[1]
AGG = ROOT / "data" / "aggregated"
CODES = [f"X{x}Y{y}" for x in range(1, 5) for y in range(1, 5)]


def read_matrix(name):
    path = AGG / f"{name}_matrix.csv"
    out = {}
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            out[row["cell_code"]] = {
                "Telegram": int(row["telegram"]),
                "Habr": int(row["habr"]),
                "Total": int(row["total"]),
            }
    return out


def counts_by_x(matrix, platform="Total"):
    return [sum(matrix[f"X{x}Y{y}"][platform] for y in range(1, 5)) for x in range(1, 5)]


def counts_by_y(matrix, platform="Total"):
    return [sum(matrix[f"X{x}Y{y}"][platform] for x in range(1, 5)) for y in range(1, 5)]


def counts_by_y_habr_article_grouping(matrix):
    """Article protocol: group sparse Habr Y categories as Y1+Y2, Y3, Y4."""
    habr_y = counts_by_y(matrix, "Habr")
    return [habr_y[0] + habr_y[1], habr_y[2], habr_y[3]]


def simpson(vals):
    total = sum(vals)
    if total == 0:
        return 0.0
    return 1.0 - sum((v / total) ** 2 for v in vals)


def cramer(table):
    if chi2_contingency is None:
        return None, None, None
    chi2, p, dof, expected = chi2_contingency(table)
    n = sum(sum(row) for row in table)
    v = math.sqrt(chi2 / (n * min(len(table) - 1, len(table[0]) - 1)))
    return v, p, chi2


def print_test(label, table):
    v, p, chi2 = cramer(table)
    if v is None:
        print(f"{label}: scipy unavailable; table={table}")
    else:
        print(f"{label}: V={v:.3f}, p={p:.4g}, chi2={chi2:.2f}, table={table}")


def main():
    yandex = read_matrix("yandex")
    sber = read_matrix("sberbank")
    for platform in ["Total", "Telegram"]:
        print_test(f"X axis, {platform}", [counts_by_x(yandex, platform), counts_by_x(sber, platform)])
        print_test(f"Y axis, {platform}", [counts_by_y(yandex, platform), counts_by_y(sber, platform)])
    print_test("X axis, Habr", [counts_by_x(yandex, "Habr"), counts_by_x(sber, "Habr")])
    print_test(
        "Y axis, Habr (article grouping: Y1+Y2 / Y3 / Y4)",
        [counts_by_y_habr_article_grouping(yandex), counts_by_y_habr_article_grouping(sber)],
    )
    for name, matrix in [("Yandex", yandex), ("Sberbank", sber)]:
        for platform in ["Total", "Telegram", "Habr"]:
            vals = [matrix[c][platform] for c in CODES]
            print(f"Simpson {name} {platform}: {simpson(vals):.3f}")

if __name__ == "__main__":
    main()
