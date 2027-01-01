"""Expense tracker (EdVyro Python Task 1).

python tracker.py add --date 2026-12-07 --category Food --amount 120 --note "Lunch"
python tracker.py list
python tracker.py summary --month 2026-12
python tracker.py --file sample_data/expenses_sample.csv summary --month 2026-11
"""

import argparse
import csv
import datetime
import math
import os
import re
import sys

FIELDS = ["date", "category", "amount", "note"]
CATEGORIES = ["Food", "Travel", "Books", "Mobile", "Rent", "Fun", "Other"]
DEFAULT_FILE = "expenses.csv"


def parse_amount(text):
    """Return a positive float. Raise ValueError with a clear message if the text is empty,
    not a number, zero or negative. Ignore spaces around the number."""
    text = text.strip()
    if not text:
        raise ValueError("Amount is empty. Type a number, for example 120.")
    try:
        amount = float(text)
    except ValueError:
        raise ValueError(f"'{text}' is not a number. Type a number like 120.") from None
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Amount must be a number greater than 0.")
    return amount


def parse_date(text):
    """Accept YYYY-MM-DD only and return a datetime.date. Raise ValueError with a clear message otherwise."""
    message = f"'{text}' is not a valid date. Use YYYY-MM-DD, like 2026-12-07."
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise ValueError(message)
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        raise ValueError(message) from None


def load_expenses(path):
    """Return a list of dicts with keys FIELDS (amount as float).
    A file that does not exist yet means no expenses: return an empty list."""
    if not os.path.exists(path):
        return []
    expenses = []
    with open(path, newline="", encoding="utf-8-sig") as file:
        for number, row in enumerate(csv.DictReader(file), start=2):
            try:
                expense = {
                    "date": parse_date(row["date"]).isoformat(),
                    "category": row["category"],
                    "amount": parse_amount(row["amount"]),
                    "note": row["note"] or "",
                }
            except (KeyError, TypeError, AttributeError, ValueError):
                raise ValueError(
                    f"Line {number} of {path} is damaged. Fix it."
                ) from None
            expenses.append(expense)
    return expenses


def save_expense(path, expense):
    """Append one expense dict to the CSV file, writing the header row if the file is new."""
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    needs_newline = False
    if not is_new:
        with open(path, "rb") as file:
            file.seek(-1, os.SEEK_END)
            needs_newline = file.read(1) != b"\n"
    with open(path, "a", newline="", encoding="utf-8") as file:
        if needs_newline:
            file.write("\n")
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(expense)


def month_summary(expenses, month):
    """month is 'YYYY-MM'. Return a dict:
    {"total": float, "by_category": {category: float}, "largest": the largest expense dict or None, "count": int}
    """
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ValueError(f"'{month}' is not a valid month. Use YYYY-MM, like 2026-12.")
    rows = [e for e in expenses if e["date"].startswith(month)]
    by_category = {}
    for e in rows:
        by_category[e["category"]] = by_category.get(e["category"], 0) + e["amount"]
    return {
        "total": sum(e["amount"] for e in rows),
        "by_category": by_category,
        "largest": max(rows, key=lambda e: e["amount"], default=None),
        "count": len(rows),
    }


def print_summary(month, summary):
    """Print the result of month_summary as an aligned report."""
    if summary["count"] == 0:
        print(f"No expenses found for {month}.")
        return
    print(f"Summary for {month} ({summary['count']} expenses)")
    print(f"Total spent: Rs {summary['total']:.2f}")
    print("\nBy category:")
    ranked = sorted(summary["by_category"].items(), key=lambda x: x[1], reverse=True)
    for category, total in ranked:
        print(f"  {category:<8} Rs {total:>9.2f}")
    top = summary["largest"]
    print(
        f"\nLargest expense: Rs {top['amount']:.2f} on {top['date']} "
        f"({top['category']}: {top['note']})"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Track daily expenses.")
    parser.add_argument(
        "--file", default=DEFAULT_FILE, help="CSV file to use (default: expenses.csv)"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="add an expense")
    add.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="YYYY-MM-DD (default: today)",
    )
    add.add_argument("--category", required=True, choices=CATEGORIES)
    add.add_argument("--amount", required=True)
    add.add_argument("--note", default="")
    sub.add_parser("list", help="list all expenses")
    summary = sub.add_parser("summary", help="summary for one month")
    summary.add_argument("--month", required=True, help="YYYY-MM")
    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            expense = {
                "date": parse_date(args.date).isoformat(),
                "category": args.category,
                "amount": parse_amount(args.amount),
                "note": args.note,
            }
            save_expense(args.file, expense)
            print(
                f"Saved: {expense['date']}  {expense['category']}  Rs {expense['amount']:.2f}"
            )
        elif args.command == "list":
            for e in load_expenses(args.file):
                print(
                    f"{e['date']}  {e['category']:<8} Rs {e['amount']:>9.2f}  {e['note']}"
                )
        else:
            result = month_summary(load_expenses(args.file), args.month)
            print_summary(args.month, result)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    except OSError as err:
        print(f"Error: cannot use the file: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
