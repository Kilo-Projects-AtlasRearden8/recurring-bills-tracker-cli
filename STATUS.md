STATUS
======

What was built
--------------
A local-first Python CLI for tracking recurring bills and subscriptions.
It tracks bill name, amount, interval (weekly/monthly/yearly), due day, start date,
next due date, and payment history. Data is stored in a local JSON file
(`bills.json` by default) and can be exported to CSV. No cloud accounts, no API
keys, no subscriptions, no personal data leaves your machine.

Files
-----
- bills.py            - CLI implementation (argparse, stdlib only)
- tests/test_bills.py - pytest suite covering date math (6 tests)
- README.md           - usage, commands, credit to Asdale Dynamics, LLC
- LICENSE             - MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- idea.md             - product idea record with VERDICT: BUILD
- STATUS.md           - this file

How to run
----------
Prerequisites: Python 3 (tested with 3.13.5). No pip dependencies.

Add a bill:
  python3 bills.py add --name "AI Writing Tool" --amount 9.99 --interval monthly --due-day 15 --start-date 2026-01-15

List tracked bills:
  python3 bills.py list

Show bills due soon (next 30 days by default):
  python3 bills.py due --ahead 60

Record a payment:
  python3 bills.py pay --name "AI Writing Tool" --date 2026-02-15 --amount 9.99

Remove a bill:
  python3 bills.py remove --name "AI Writing Tool"

Export to CSV:
  python3 bills.py export --file bills.csv

Use --storage <file> on any command to pick a different JSON storage file.

Verification results
--------------------
- python3 -m pytest tests/ : 6 passed (date math: monthly rollover, short-month
  clamping, yearly Feb 29 leap-year handling, weekly cadence, post-payment advance)
- CLI smoke test: add, list, due, pay, export all ran successfully and produced
  correct output and a valid bills.csv.
- python3 bills.py with no arguments prints help and exits with code 1.

Known gaps
----------
- Due-day display shows negative day counts when a bill is already overdue.
- No interactive prompts or reminders/notifications outside the CLI.
- Storage file must be managed by the user (backups, sync).
- Intervals are limited to weekly, monthly, yearly.

Credit
------
Built by Asdale Dynamics, LLC. Copyright (c) 2026 Asdale Dynamics, LLC.
