# Document Batch Processor

A zero-dependency Python utility for batch-cleaning CSV files, validating required fields, aggregating totals, and generating reports.

## Why

Small teams often receive messy CSV or spreadsheet exports from different systems. This project shows how repetitive document cleanup can be turned into a repeatable script.

## Features

- Reads all CSV files from an input directory.
- Cleans whitespace and normalizes money values.
- Validates required fields.
- Aggregates totals by category.
- Writes a normalized CSV.
- Writes a Markdown report.

## Quick Start

```sh
python3 processor.py \
  --config config.example.json \
  --input-dir examples/input \
  --output-dir examples/output
```

Output:

- `examples/output/normalized.csv`
- `examples/output/report.md`

## Example Use Cases

- Clean exported orders before importing them into another system.
- Summarize invoices by client or category.
- Validate required fields in operational spreadsheets.
- Convert messy business files into clean reports.

## Tech Stack

- Python standard library
- CSV parsing
- JSON configuration
- Markdown report generation

## What I Would Improve Next

- Excel `.xlsx` support with `openpyxl`.
- PDF text extraction for invoice workflows.
- Custom validation rules per client.
- Email delivery for generated reports.
