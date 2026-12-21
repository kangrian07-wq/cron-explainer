#!/usr/bin/env python3
"""Explain a 5-field cron expression and list its next runs.

Supports *, lists, ranges, steps and JAN-DEC / SUN-SAT names, with the
standard cron rule that day-of-month OR day-of-week matches when both are
restricted. Standard library only.
"""
import argparse
from datetime import datetime, timedelta

MONTHS = {n: i + 1 for i, n in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}
DAYS = {n: i for i, n in enumerate(["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"])}
FIELDS = [("minute", 0, 59, {}), ("hour", 0, 23, {}),
          ("day of month", 1, 31, {}), ("month", 1, 12, MONTHS),
          ("day of week", 0, 7, DAYS)]

def parse_field(text, low, high, names):
    values = set()
    for part in text.split(","):
        step = 1
        if "/" in part:
            part, step_text = part.split("/", 1)
            step = int(step_text)
            if step < 1:
                raise ValueError(f"step must be >= 1 in {text!r}")
        if part == "*":
            start, end = low, high
        elif "-" in part:
            a, b = part.split("-", 1)
            start, end = _value(a, names), _value(b, names)
        else:
            start = end = _value(part, names)
        if not (low <= start <= high and low <= end <= high) or start > end:
            raise ValueError(f"value out of range {low}-{high} in {text!r}")
        values.update(range(start, end + 1, step))
    return values

def _value(token, names):
    token = token.strip().upper()
    if token in names:
        return names[token]
    return int(token)

class Cron:
    def __init__(self, expression):
        parts = expression.split()
        if len(parts) != 5:
            raise ValueError("expected 5 fields: minute hour day-of-month month day-of-week")
        self.expression = expression
        self.raw = parts
        self.sets = [parse_field(p, lo, hi, names)
                     for p, (_, lo, hi, names) in zip(parts, FIELDS)]
        if 7 in self.sets[4]:            # 7 is also Sunday
            self.sets[4].discard(7)
            self.sets[4].add(0)

    def matches(self, dt):
        minute, hour, dom, month, dow = self.sets
        if dt.minute not in minute or dt.hour not in hour or dt.month not in month:
            return False
        dom_match = dt.day in dom
        dow_match = (dt.weekday() + 1) % 7 in dow   # Mon=0 -> cron Sun=0
        dom_restricted = self.raw[2] != "*"
        dow_restricted = self.raw[4] != "*"
        if dom_restricted and dow_restricted:
            return dom_match or dow_match   # classic cron OR rule
        return dom_match and dow_match

    def next_runs(self, start, count=5):
        runs, dt = [], start.replace(second=0, microsecond=0) + timedelta(minutes=1)
        limit = dt + timedelta(days=366 * 5)
        while len(runs) < count and dt <= limit:
            if self.matches(dt):
                runs.append(dt)
            dt += timedelta(minutes=1)
        return runs

    def explain(self):
        names = ["minute", "hour", "day-of-month", "month", "day-of-week"]
        bits = []
        for raw, name in zip(self.raw, names):
            bits.append(f"every {name}" if raw == "*" else f"{name} = {raw}")
        return "; ".join(bits)

def main(argv=None):
    p = argparse.ArgumentParser(description="Explain a cron expression.")
    p.add_argument("expression", help='e.g. "30 9 * * MON-FRI"')
    p.add_argument("--next", type=int, default=5, help="how many next runs to show")
    p.add_argument("--from", dest="start", help="start time ISO format (default: now)")
    a = p.parse_args(argv)
    try:
        cron = Cron(a.expression)
    except ValueError as e:
        p.error(str(e))
    start = datetime.fromisoformat(a.start) if a.start else datetime.now()
    print(f"{a.expression}  ->  {cron.explain()}")
    for run in cron.next_runs(start, a.next):
        print(" ", run.strftime("%Y-%m-%d %H:%M %a"))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
