# Expense tracker

## What it does
A terminal program that records daily expenses, saves them to a CSV file and prints a monthly summary.
It rejects empty, text, zero and negative amounts with a clear message.

## Install
Needs Python 3.10 or newer (`python --version`).
```
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## Run
```
python tracker.py add --category Food --amount 120 --note "Lunch"
python tracker.py list
python tracker.py summary --month 2026-12
python tracker.py --file sample_data/expenses_sample.csv summary --month 2026-11
```
`--date YYYY-MM-DD` is optional (default: today).
Categories: Food, Travel, Books, Mobile, Rent, Fun, Other.

## Sample output
```
$ python tracker.py add --date 2026-12-07 --category Food --amount 120 --note "Lunch"
Saved: 2026-12-07  Food  Rs 120.00
$ python tracker.py add --date 2026-12-08 --category Books --amount 450 --note "Exam guide"
Saved: 2026-12-08  Books  Rs 450.00
$ python tracker.py summary --month 2026-12
Summary for 2026-12 (2 expenses)
Total spent: Rs 570.00

By category:
  Books    Rs    450.00
  Food     Rs    120.00

Largest expense: Rs 450.00 on 2026-12-08 (Books: Exam guide)
$ python tracker.py add --category Food --amount -20
Error: Amount must be a number greater than 0.
$ python tracker.py add --category Food --amount ""
Error: Amount is empty. Type a number, for example 120.
```
```
$ python tracker.py --file sample_data/expenses_sample.csv summary --month 2026-11
Summary for 2026-11 (27 expenses)
Total spent: Rs 12026.00

By category:
  Rent     Rs   4500.00
  Travel   Rs   1962.00
  Fun      Rs   1762.00
  Food     Rs   1622.00
  Mobile   Rs   1146.00
  Books    Rs    710.00
  Other    Rs    324.00

Largest expense: Rs 4500.00 on 2026-11-01 (Rent: PG rent share)
```

## Tests
```
pytest -q
```

## Notes
- Data is stored in `expenses.csv` in the folder you run the program from.
- Amounts are stored as floats, which is enough for a personal tracker.
- Next step: a monthly budget per category with a warning.
