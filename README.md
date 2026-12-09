# CSV Order Cleaning Demo

[![Tests](https://github.com/snufy89/csv-cleaning-demo/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/snufy89/csv-cleaning-demo/actions/workflows/tests.yml)

A small Python tool that standardizes fictional order data without silently discarding questionable records. The sample yields **10 clean orders and 5 rows for review from 15 input records**.

## Run it

Python 3.10 or newer. No third-party packages. Run from the repository root:

```sh
python clean_orders.py data/orders.csv out
```

The tool writes `out/clean_orders.csv` and `out/review_orders.csv` without editing the input. Use a new output directory on subsequent runs. Compare the output with the [clean sample](examples/clean_orders.csv) and the [review sample](examples/review_orders.csv).

## Cleaning rules

- Normalize order IDs and customer whitespace; represent positive amounts with two decimal places.
- Keep the first valid row for a repeated ID; send later duplicates to review.
- Flag missing customers, invalid IDs or amounts, and incorrect column counts. Preserve original field values, the source line (ending line for quoted multiline records), and the reason for review.
- Stop on an unexpected header or CSV parse error. Input must be UTF-8; a byte order mark is accepted.

This is a small, in-memory demo with synthetic data. It does not sanitize spreadsheet formulas. If adapting the tool for untrusted data, do not open its output in spreadsheet software without first securing the import.

## Verify

```sh
python -m unittest -v
```

The tests verify the exact sample output, invalid rows, duplicate handling, and protection against accidentally overwriting the previous output.
