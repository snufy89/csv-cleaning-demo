"""Normalize a small order CSV and separate rows that need review."""
import argparse
import csv
import re
from decimal import Decimal
from pathlib import Path

FIELDS = ("order_id", "customer", "amount")
REVIEW_FIELDS = ("line", *FIELDS, "reason", "extra_values")
ORDER_ID = re.compile(r"ORD-[0-9]{3}")
AMOUNT = re.compile(r"[0-9]{1,12}(?:\.[0-9]{1,2})?")


def clean_orders(rows):
    clean, review, seen = [], [], set()
    for line, row in rows:
        raw = {field: row[field] or "" for field in FIELDS}
        order_id = raw["order_id"].strip().upper()
        customer = " ".join(raw["customer"].split())
        amount = raw["amount"].strip()
        extras = row.get(None) or []
        if extras or any(row[field] is None for field in FIELDS):
            reason = "wrong_column_count"
        elif not ORDER_ID.fullmatch(order_id):
            reason = "invalid_order_id"
        elif not customer:
            reason = "missing_customer"
        elif not AMOUNT.fullmatch(amount) or Decimal(amount) <= 0:
            reason = "invalid_amount"
        elif order_id in seen:
            reason = "duplicate_order_id"
        else:
            seen.add(order_id)
            clean.append(dict(order_id=order_id, customer=customer, amount=f"{Decimal(amount):.2f}"))
            continue
        review.append(dict(line=line, **raw, reason=reason, extra_values=repr(extras) if extras else ""))
    return clean, review


def read_orders(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"Expected CSV header: {','.join(FIELDS)}")
        return clean_orders((reader.line_num, row) for row in reader)


def write_csv(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_dir", type=Path, help="Directory that does not exist yet")
    args = parser.parse_args()
    try:
        clean, review = read_orders(args.input_csv)
        args.output_dir.mkdir()
        write_csv(args.output_dir / "clean_orders.csv", FIELDS, clean)
        write_csv(args.output_dir / "review_orders.csv", REVIEW_FIELDS, review)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(f"Input: {len(clean) + len(review)} | Clean: {len(clean)} | Review: {len(review)}")


if __name__ == "__main__":
    main()
