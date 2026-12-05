# email-mailbox-quota-forecaster

Forecast when each mailbox will fill up from quota, current use and daily growth in a CSV: FULL, URGENT (14 days or less), WATCH (60 days or less), OK or STABLE.

Sample input is included (sample-mailboxes.csv).

## How to run

```sh
python3 main.py sample-mailboxes.csv
```

## Example output

```
Mailbox quota forecast: 6 mailboxes
finance@company.local: 20480 of 20480 MB used (100%) - FULL (mailbox is at its quota)
support@company.local: 48640 of 51200 MB used (95%) - URGENT (full in 8 days)
sales@company.local: 23040 of 25600 MB used (90%) - WATCH (full in 40 days)
hr@company.local: 10240 of 51200 MB used (20%) - OK (full in 320 days)
admin@company.local: 3000 of 10240 MB used (29%) - OK (full in 724 days)
info@company.local: 5120 of 10240 MB used (50%) - STABLE (not growing, no fill date)
1 full, 1 urgent, 1 watch, 2 OK, 1 stable.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
