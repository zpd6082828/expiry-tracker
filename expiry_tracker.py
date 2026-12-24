#!/usr/bin/env python3
"""Track expiry dates for vouchers, coupons, subscriptions and certificates.

A tiny zero-dependency CLI. Items are stored as JSON; the tool lists what
expires soon so nothing valuable lapses unnoticed.
"""
import argparse
import json
import sys
from dataclasses import dataclass, asdict, field
from datetime import date, datetime
from pathlib import Path

DEFAULT_FILE = Path.home() / ".expiry-tracker.json"


@dataclass
class Item:
    name: str
    expires: str  # ISO date YYYY-MM-DD
    note: str = ""
    value: float = 0.0
    tags: list[str] = field(default_factory=list)

    @property
    def expiry_date(self) -> date:
        return datetime.strptime(self.expires, "%Y-%m-%d").date()

    def days_left(self, today: date | None = None) -> int:
        return (self.expiry_date - (today or date.today())).days


def load(path: Path) -> list[Item]:
    if not path.exists():
        return []
    return [Item(**row) for row in json.loads(path.read_text(encoding="utf-8"))]


def save(path: Path, items: list[Item]) -> None:
    path.write_text(
        json.dumps([asdict(i) for i in items], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def add_item(items: list[Item], item: Item) -> list[Item]:
    item.expiry_date  # validate date format
    if any(i.name == item.name for i in items):
        raise ValueError(f"item already exists: {item.name}")
    return items + [item]


def remove_item(items: list[Item], name: str) -> list[Item]:
    kept = [i for i in items if i.name != name]
    if len(kept) == len(items):
        raise ValueError(f"no such item: {name}")
    return kept


def upcoming(items: list[Item], within_days: int, today: date | None = None,
             tag: str | None = None) -> list[Item]:
    return sorted(
        (i for i in items if i.days_left(today) <= within_days
         and (tag is None or tag in i.tags)),
        key=lambda i: i.expiry_date,
    )


def to_ics(items: list[Item], remind_days: int = 1) -> str:
    """Render items as an iCalendar file with a reminder before expiry."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//expiry-tracker//EN"]
    for i in items:
        uid = i.name.replace(" ", "-").lower() + "@expiry-tracker"
        lines += ["BEGIN:VEVENT", f"UID:{uid}",
                  f"DTSTART;VALUE=DATE:{i.expiry_date:%Y%m%d}",
                  f"SUMMARY:Expires: {i.name}",
                  "BEGIN:VALARM", "ACTION:DISPLAY",
                  f"TRIGGER:-P{remind_days}D",
                  f"DESCRIPTION:{i.name} expires {i.expires}",
                  "END:VALARM", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def format_item(item: Item, today: date | None = None) -> str:
    days = item.days_left(today)
    when = f"{days}d left" if days >= 0 else f"expired {-days}d ago"
    value = f"  value={item.value:g}" if item.value else ""
    note = f"  {item.note}" if item.note else ""
    tags = "  [" + ",".join(item.tags) + "]" if item.tags else ""
    return f"{item.expires}  {when:>14}  {item.name}{value}{tags}{note}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add an item")
    p_add.add_argument("name")
    p_add.add_argument("expires", help="expiry date YYYY-MM-DD")
    p_add.add_argument("--note", default="")
    p_add.add_argument("--value", type=float, default=0.0)
    p_add.add_argument("--tag", action="append", default=[], help="repeatable tag")

    p_rm = sub.add_parser("remove", help="remove an item by name")
    p_rm.add_argument("name")

    p_list = sub.add_parser("list", help="list items expiring within N days")
    p_list.add_argument("--within", type=int, default=30)
    p_list.add_argument("--tag", default=None, help="only items with this tag")

    p_ics = sub.add_parser("export-ics", help="export reminders as .ics for calendar apps")
    p_ics.add_argument("--remind-days", type=int, default=1)

    args = parser.parse_args(argv)
    items = load(args.file)
    try:
        if args.command == "add":
            items = add_item(items, Item(args.name, args.expires, args.note, args.value, args.tag))
            save(args.file, items)
            print(f"added: {args.name} expires {args.expires}")
        elif args.command == "remove":
            items = remove_item(items, args.name)
            save(args.file, items)
            print(f"removed: {args.name}")
        elif args.command == "list":
            rows = upcoming(items, args.within, tag=args.tag)
            if not rows:
                print(f"nothing expires within {args.within} days")
            for item in rows:
                print(format_item(item))
        elif args.command == "export-ics":
            sys.stdout.write(to_ics(items, args.remind_days))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
