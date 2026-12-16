# Recurring Bills Tracker CLI

A local-first Python command-line tool for tracking recurring bills and subscriptions: due dates, payments, and CSV export. Built by Asdale Dynamics, LLC.

No cloud accounts, no API keys, no subscriptions. Your data stays in a JSON file on your own machine.

## Usage

Run the CLI directly with Python 3. Nothing to install.

```bash
python3 bills.py add --name "AI Writing Tool" --amount 9.99 --interval monthly --due-day 15 --start-date 2026-01-15
python3 bills.py add --name "Web Hosting" --amount 20.00 --interval yearly --due-day 1 --start-date 2026-06-01
python3 bills.py list
python3 bills.py due
python3 bills.py pay --name "AI Writing Tool" --date 2026-02-15 --amount 9.99
python3 bills.py due
python3 bills.py export --file bills.csv
```

### Commands

| Command | Purpose |
|---------|---------|
| `add` | Record a new recurring bill |
| `list` | Show all tracked bills and their next due date |
| `due` | Show bills due within the next 30 days (`--ahead 60` to change the window) |
| `pay` | Record a payment and advance the next due date |
| `remove` | Delete a tracked bill |
| `export` | Write all bills to a CSV file |

Every command accepts `--storage <file>` to use a different JSON storage file (default: `bills.json`).

### Examples

Add a monthly subscription:

```bash
python3 bills.py add --name "AI Writing Tool" --amount 9.99 --interval monthly --due-day 15 --start-date 2026-01-15
```

List everything you are tracking:

```bash
python3 bills.py list
```

See what is due soon:

```bash
python3 bills.py due
```

Record a payment:

```bash
python3 bills.py pay --name "AI Writing Tool" --date 2026-02-15 --amount 9.99
```

Export your billing records (for bookkeeping or taxes):

```bash
python3 bills.py export --file bills.csv
```

## Storage

Bills are stored locally in a plain JSON file (`bills.json` by default). Nothing is ever sent to a server, and no personal data leaves your machine.

## Tests

Run the offline test suite (date math and occurrence logic):

```bash
python3 -m pytest tests/
```

## Credit

Built by Asdale Dynamics, LLC — beginner-friendly AI education, practical tools, and small-business helpers. Copyright (c) 2026 Asdale Dynamics, LLC.

## License

MIT License. See LICENSE.
