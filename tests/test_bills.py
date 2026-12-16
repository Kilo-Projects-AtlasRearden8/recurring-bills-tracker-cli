import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bills import occurrence_on_or_after, occurrence_after, clamp_day  # noqa: E402


def test_monthly_next_occurrence():
    bill = {"start_date": "2026-01-15", "interval": "monthly", "due_day": 15}
    assert occurrence_on_or_after(bill, date(2026, 2, 1)) == date(2026, 2, 15)
    assert occurrence_on_or_after(bill, date(2026, 2, 15)) == date(2026, 2, 15)
    assert occurrence_on_or_after(bill, date(2026, 2, 16)) == date(2026, 3, 15)
    assert occurrence_on_or_after(bill, date(2025, 12, 1)) == date(2026, 1, 15)


def test_monthly_clamp_short_month():
    bill = {"start_date": "2026-01-31", "interval": "monthly", "due_day": 31}
    assert occurrence_on_or_after(bill, date(2026, 2, 1)) == date(2026, 2, 28)
    assert occurrence_on_or_after(bill, date(2026, 2, 28)) == date(2026, 2, 28)
    assert occurrence_on_or_after(bill, date(2026, 3, 1)) == date(2026, 3, 31)


def test_yearly_leap_year():
    bill = {"start_date": "2024-02-29", "interval": "yearly", "due_day": 29}
    assert occurrence_on_or_after(bill, date(2025, 1, 1)) == date(2025, 2, 28)
    assert occurrence_on_or_after(bill, date(2028, 2, 28)) == date(2028, 2, 29)


def test_weekly():
    bill = {"start_date": "2026-01-05", "interval": "weekly", "due_day": 5}
    assert occurrence_on_or_after(bill, date(2026, 1, 5)) == date(2026, 1, 5)
    assert occurrence_on_or_after(bill, date(2026, 1, 6)) == date(2026, 1, 12)
    assert occurrence_on_or_after(bill, date(2026, 1, 12)) == date(2026, 1, 12)


def test_clamp_day():
    assert clamp_day(2026, 2, 31) == 28
    assert clamp_day(2024, 2, 31) == 29
    assert clamp_day(2026, 4, 31) == 30
    assert clamp_day(2026, 1, 15) == 15


def test_occurrence_after_payment():
    bill = {"start_date": "2026-01-15", "interval": "monthly", "due_day": 15}
    assert occurrence_after(bill, date(2026, 2, 15)) == date(2026, 3, 15)
    assert occurrence_after(bill, date(2026, 2, 14)) == date(2026, 2, 15)

    weekly = {"start_date": "2026-01-05", "interval": "weekly", "due_day": 5}
    assert occurrence_after(weekly, date(2026, 1, 5)) == date(2026, 1, 12)
    assert occurrence_after(weekly, date(2026, 1, 11)) == date(2026, 1, 12)
