# cron-explainer

Paste a cron expression, get a plain-English breakdown and the next run
times — before you deploy it and find out the hard way. Zero dependencies.

Supports `*`, lists (`1,15`), ranges (`MON-FRI`), steps (`*/15`), month and
weekday names, and the classic cron rule that day-of-month **or** day-of-week
matches when both are restricted.

## Try it in 1 minute

```bash
git clone https://github.com/kangrian07-wq/cron-explainer
cd cron-explainer
python3 cron_explainer.py "30 9 * * MON-FRI"
```

```text
30 9 * * MON-FRI  ->  minute = 30; hour = 9; every day-of-month; every month; day-of-week = MON-FRI
  2026-12-22 09:30 Tue
  ...
```

Options: `--next N` (default 5), `--from 2026-12-21T08:00` to preview from
any start time — handy for checking month-end and leap-day schedules.

## Tests

```bash
python3 -m unittest -v
```
