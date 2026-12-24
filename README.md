# expiry-tracker

A tiny zero-dependency CLI that tracks expiry dates for vouchers, coupons,
subscriptions, certificates — anything valuable that silently lapses.

## Why

Exchange bonus vouchers, fee-rebate coupons, trial subscriptions and
certificates all expire on a date buried in some app. This tool keeps them
in one JSON file and tells you what expires soon, sorted by urgency.

## Usage

```bash
# add items
python3 expiry_tracker.py add "Gate position voucher" 2026-12-23 --value 10 --note "DOGEUSDT 5x"
python3 expiry_tracker.py add "Fee rebate voucher" 2026-12-27 --value 15

# what expires within 7 days?
python3 expiry_tracker.py list --within 7

# remove a used/expired item
python3 expiry_tracker.py remove "Gate position voucher"
```

Data lives in `~/.expiry-tracker.json` by default; override with `--file`.

## Development

```bash
python3 -m pytest tests/
```

Requires Python 3.10+. No third-party dependencies.

## License

MIT

## Tags and calendar export (v0.2)

```bash
python3 expiry_tracker.py add "Gate fee voucher" 2026-12-27 --value 15 --tag gate
python3 expiry_tracker.py list --within 30 --tag gate
python3 expiry_tracker.py export-ics --remind-days 2 > reminders.ics  # import into any calendar app
```
