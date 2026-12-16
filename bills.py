import argparse
import calendar
import csv
import json
import os
import sys
from datetime import date, datetime, timedelta

DEFAULT_STORAGE = "bills.json"
INTERVALS = ("weekly", "monthly", "yearly")


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def format_date(value):
    return value.isoformat()


def clamp_day(year, month, day):
    return min(day, calendar.monthrange(year, month)[1])


def as_date(value):
    if isinstance(value, str):
        return parse_date(value)
    return value


def occurrence_on_or_after(bill, reference):
    start = as_date(bill["start_date"])
    interval = bill["interval"]
    due_day = bill.get("due_day") or start.day
    reference = max(reference, start)
    if interval == "weekly":
        days = (reference - start).days
        if days <= 0:
            return start
        weeks = (days + 6) // 7
        return start + timedelta(weeks=weeks)
    if interval == "monthly":
        n = 0
        while True:
            year = start.year + (start.month - 1 + n) // 12
            month = (start.month - 1 + n) % 12 + 1
            candidate = date(year, month, clamp_day(year, month, due_day))
            if candidate >= reference:
                return candidate
            n += 1
    if interval == "yearly":
        n = 0
        while True:
            year = start.year + n
            candidate = date(year, start.month, clamp_day(year, start.month, start.day))
            if candidate >= reference:
                return candidate
            n += 1
    return start


def occurrence_after(bill, after):
    start = as_date(bill["start_date"])
    interval = bill["interval"]
    due_day = bill.get("due_day") or start.day
    if interval == "weekly":
        days = (after - start).days
        weeks = days // 7 + 1
        return start + timedelta(weeks=weeks)
    if interval == "monthly":
        n = 0
        while True:
            year = start.year + (start.month - 1 + n) // 12
            month = (start.month - 1 + n) % 12 + 1
            candidate = date(year, month, clamp_day(year, month, due_day))
            if candidate > after:
                return candidate
            n += 1
    if interval == "yearly":
        n = 0
        while True:
            year = start.year + n
            candidate = date(year, start.month, clamp_day(year, start.month, start.day))
            if candidate > after:
                return candidate
            n += 1
    return after + timedelta(days=1)


def load_storage(path):
    if not os.path.exists(path):
        return {"bills": []}
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_storage(path, data):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)


def find_bill(data, name):
    for bill in data["bills"]:
        if bill["name"] == name:
            return bill
    return None


def cmd_add(args):
    data = load_storage(args.storage)
    if find_bill(data, args.name):
        print(f"Bill already exists: {args.name}")
        return 1
    start = parse_date(args.start_date)
    bill = {
        "name": args.name,
        "amount": float(args.amount),
        "interval": args.interval,
        "due_day": args.due_day,
        "start_date": format_date(start),
        "next_due": format_date(occurrence_on_or_after(
            {"start_date": format_date(start), "interval": args.interval, "due_day": args.due_day},
            max(date.today(), start),
        )),
        "payments": [],
        "notes": args.notes or "",
    }
    data["bills"].append(bill)
    save_storage(args.storage, data)
    print(f"Added {args.name} - ${args.amount} {args.interval}, next due {bill['next_due']}")
    return 0


def cmd_list(args):
    data = load_storage(args.storage)
    if not data["bills"]:
        print("No bills tracked yet.")
        return 0
    print(f"{'Name':<28} {'Amount':<9} {'Interval':<10} {'Next Due':<12}")
    print("-" * 62)
    for bill in data["bills"]:
        print(f"{bill['name']:<28} ${bill['amount']:<8.2f} {bill['interval']:<10} {bill['next_due']:<12}")
    return 0


def cmd_due(args):
    data = load_storage(args.storage)
    today = date.today()
    window = today + timedelta(days=args.ahead)
    upcoming = []
    for bill in data["bills"]:
        due = parse_date(bill["next_due"])
        if due <= window:
            upcoming.append((due, bill))
    upcoming.sort(key=lambda item: item[0])
    if not upcoming:
        print("No bills due in the next {} day(s).".format(args.ahead))
        return 0
    print(f"{'Next Due':<12} {'Days':<6} {'Name':<28} {'Amount':<9}")
    print("-" * 60)
    for due, bill in upcoming:
        print(f"{due.isoformat():<12} {(due - today).days:<6} {bill['name']:<28} ${bill['amount']:<8.2f}")
    return 0


def cmd_pay(args):
    data = load_storage(args.storage)
    bill = find_bill(data, args.name)
    if bill is None:
        print(f"No such bill: {args.name}")
        return 1
    paid_on = parse_date(args.date)
    amount = float(args.amount) if args.amount is not None else bill["amount"]
    bill.setdefault("payments", []).append({"date": format_date(paid_on), "amount": amount})
    bill["next_due"] = format_date(occurrence_after(bill, paid_on))
    save_storage(args.storage, data)
    print(f"Recorded payment of ${amount:.2f} for {args.name} on {paid_on.isoformat()}. Next due {bill['next_due']}")
    return 0


def cmd_remove(args):
    data = load_storage(args.storage)
    bill = find_bill(data, args.name)
    if bill is None:
        print(f"No such bill: {args.name}")
        return 1
    data["bills"] = [b for b in data["bills"] if b["name"] != args.name]
    save_storage(args.storage, data)
    print(f"Removed {args.name}")
    return 0


def cmd_export(args):
    data = load_storage(args.storage)
    with open(args.file, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["name", "amount", "interval", "due_day", "start_date", "next_due", "payments", "notes"])
        for bill in data["bills"]:
            payments = ";".join("{}={:.2f}".format(p["date"], p["amount"]) for p in bill.get("payments", []))
            writer.writerow([
                bill["name"],
                bill["amount"],
                bill["interval"],
                bill.get("due_day", ""),
                bill["start_date"],
                bill["next_due"],
                payments,
                bill.get("notes", ""),
            ])
    print(f"Exported {len(data['bills'])} bill(s) to {args.file}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="Track recurring bills and subscriptions locally.")
    storage = argparse.ArgumentParser(add_help=False)
    storage.add_argument("--storage", default=DEFAULT_STORAGE, help="JSON storage file (default: bills.json)")
    sub = parser.add_subparsers(dest="command")

    add = sub.add_parser("add", parents=[storage], help="Add a recurring bill")
    add.add_argument("--name", required=True)
    add.add_argument("--amount", required=True, type=float)
    add.add_argument("--interval", choices=INTERVALS, default="monthly")
    add.add_argument("--due-day", type=int, default=None)
    add.add_argument("--start-date", required=True)
    add.add_argument("--notes", default="")

    sub.add_parser("list", parents=[storage], help="List all tracked bills")

    due = sub.add_parser("due", parents=[storage], help="Show bills coming due")
    due.add_argument("--ahead", type=int, default=30)

    pay = sub.add_parser("pay", parents=[storage], help="Record a payment")
    pay.add_argument("--name", required=True)
    pay.add_argument("--date", required=True)
    pay.add_argument("--amount", type=float, default=None)

    sub.add_parser("remove", parents=[storage], help="Remove a bill").add_argument("--name", required=True)

    export = sub.add_parser("export", parents=[storage], help="Export bills to CSV")
    export.add_argument("--file", required=True)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1
    commands = {
        "add": cmd_add,
        "list": cmd_list,
        "due": cmd_due,
        "pay": cmd_pay,
        "remove": cmd_remove,
        "export": cmd_export,
    }
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
