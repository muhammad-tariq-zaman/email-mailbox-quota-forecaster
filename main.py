"""Forecast when each mailbox will fill up, from a CSV.

Usage: python3 main.py sample-mailboxes.csv
The CSV holds: mailbox, quota_mb, used_mb, growth_mb_per_day. Days
until full are (quota - used) / growth, rounded up. A mailbox is FULL
when it has already reached its quota, STABLE when it is not growing,
URGENT when it fills within 14 days, WATCH within 60 days, otherwise
OK. Mailboxes are listed soonest to fill first; stable mailboxes come
last. Rows with non-numeric values are reported and skipped.
"""
import argparse
import csv
import math
import sys

URGENT_DAYS = 14
WATCH_DAYS = 60


def load_mailboxes(path):
    boxes = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                quota = int(row["quota_mb"])
                used = int(row["used_mb"])
                growth = int(row["growth_mb_per_day"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            boxes.append({
                "mailbox": row["mailbox"], "quota": quota, "used": used,
                "growth": growth,
                "percent": round(100 * used / quota) if quota > 0 else 0,
            })
    return boxes, skipped


def days_until_full(box):
    if box["used"] >= box["quota"]:
        return 0
    if box["growth"] <= 0:
        return None
    return math.ceil((box["quota"] - box["used"]) / box["growth"])


def verdict(box):
    days = days_until_full(box)
    if days == 0:
        return ("FULL", "mailbox is at its quota")
    if days is None:
        return ("STABLE", "not growing, no fill date")
    if days <= URGENT_DAYS:
        return ("URGENT", f"full in {days} days")
    if days <= WATCH_DAYS:
        return ("WATCH", f"full in {days} days")
    return ("OK", f"full in {days} days")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="mailboxes CSV file")
    args = parser.parse_args(argv)
    boxes, skipped = load_mailboxes(args.path)
    results = [(b, days_until_full(b), *verdict(b)) for b in boxes]
    results.sort(key=lambda r: (r[1] is None, r[1] if r[1] is not None else 0,
                                r[0]["mailbox"]))
    print(f"Mailbox quota forecast: {len(results)} mailboxes")
    for box, days, label, detail in results:
        print(f"{box['mailbox']}: {box['used']} of {box['quota']} MB used "
              f"({box['percent']}%) - {label} ({detail})")
    counts = {v: sum(1 for _, _, label, _ in results if label == v)
              for v in ("FULL", "URGENT", "WATCH", "OK", "STABLE")}
    print(f"{counts['FULL']} full, {counts['URGENT']} urgent, "
          f"{counts['WATCH']} watch, {counts['OK']} OK, "
          f"{counts['STABLE']} stable.")
    if skipped:
        print(f"Skipped {skipped} row(s) with unreadable values.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
