#!/usr/bin/env python3
"""
Document Batch Processor

Zero-dependency CSV batch processor that cleans rows, validates required
fields, aggregates totals, and writes a Markdown report plus a normalized CSV.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


APP_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG = APP_DIR / "config.example.json"


def load_config(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def clean_cell(value: str) -> str:
    value = value.strip()
    value = re.sub(r"\s+", " ", value)
    return value


def parse_money(value: str) -> Decimal:
    cleaned = re.sub(r"[^0-9.\-]", "", value)
    if not cleaned:
        return Decimal("0")
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return Decimal("0")


def read_csv_files(input_dir: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for path in sorted(input_dir.glob("*.csv")):
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            for index, row in enumerate(reader, 2):
                cleaned = {clean_cell(k or ""): clean_cell(v or "") for k, v in row.items()}
                cleaned["_source_file"] = path.name
                cleaned["_source_line"] = str(index)
                rows.append(cleaned)
    return rows


def normalize_rows(rows: list[dict[str, str]], config: dict[str, Any]) -> tuple[list[dict[str, str]], list[str]]:
    required = config.get("required_fields", [])
    amount_field = config.get("amount_field", "amount")
    category_field = config.get("category_field", "category")
    normalized = []
    warnings = []

    for row in rows:
        missing = [field for field in required if not row.get(field)]
        if missing:
            warnings.append(
                f"{row.get('_source_file')}:{row.get('_source_line')} missing {', '.join(missing)}"
            )
        amount = parse_money(row.get(amount_field, "0"))
        out = dict(row)
        out[amount_field] = f"{amount:.2f}"
        out[category_field] = row.get(category_field, "Uncategorized") or "Uncategorized"
        normalized.append(out)
    return normalized, warnings


def write_outputs(rows: list[dict[str, str]], warnings: list[str], config: dict[str, Any], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    amount_field = config.get("amount_field", "amount")
    category_field = config.get("category_field", "category")
    totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))

    for row in rows:
        totals[row.get(category_field, "Uncategorized")] += parse_money(row.get(amount_field, "0"))

    fields = sorted({key for row in rows for key in row.keys()})
    normalized_path = output_dir / "normalized.csv"
    with normalized_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [
        "# Batch Processing Report",
        "",
        f"- Generated: {now}",
        f"- Rows processed: {len(rows)}",
        f"- Warnings: {len(warnings)}",
        "",
        "## Totals by Category",
        "",
        "| Category | Total |",
        "| --- | ---: |",
    ]
    for category, total in sorted(totals.items()):
        lines.append(f"| {category} | {total:.2f} |")
    lines += ["", "## Warnings", ""]
    if warnings:
        lines += [f"- {warning}" for warning in warnings]
    else:
        lines.append("No warnings.")
    lines += ["", "## Output Files", "", f"- `{normalized_path.name}`", ""]
    (output_dir / "report.md").write_text("\n".join(lines), encoding="utf-8")


def run(config_path: Path, input_dir: Path, output_dir: Path) -> int:
    config = load_config(config_path)
    rows = read_csv_files(input_dir)
    normalized, warnings = normalize_rows(rows, config)
    write_outputs(normalized, warnings, config, output_dir)
    print(output_dir / "report.md")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Batch clean and summarize CSV documents")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--input-dir", default=str(APP_DIR / "examples/input"))
    parser.add_argument("--output-dir", default=str(APP_DIR / "examples/output"))
    args = parser.parse_args(argv)
    return run(
        Path(args.config).expanduser().resolve(),
        Path(args.input_dir).expanduser().resolve(),
        Path(args.output_dir).expanduser().resolve(),
    )


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
