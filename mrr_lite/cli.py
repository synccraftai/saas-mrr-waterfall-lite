"""CLI entry point for saas-mrr-waterfall-lite."""

import argparse
import csv
import json
from pathlib import Path
from .waterfall import compute_waterfall_from_rows


def main() -> int:
    ap = argparse.ArgumentParser(description="Compute exact SaaS MRR waterfall from CSV.")
    ap.add_argument("csv_path", type=Path)
    args = ap.parse_args()
    with args.csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print(json.dumps(compute_waterfall_from_rows(rows), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
