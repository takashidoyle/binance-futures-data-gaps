"""Binance USD-M futures bars without gaps: monthly files, then daily files, then the API.

    python fill_gaps.py SOLUSDT 2022-02-01 2022-04-30              hourly bars
    python fill_gaps.py SOLUSDT 2022-02-01 2022-04-30 5m           another interval
    python fill_gaps.py SOLUSDT 2021-07-01 2021-07-31 1h premiumIndexKlines

Writes the bars as CSV to the screen (the columns of Binance's own files and, last, where
each bar came from) and a short count to the error stream. Python 3.8 or later, nothing to install.
"""
import csv
import datetime as dt
import io
import json
import sys
import urllib.error
import urllib.request
import zipfile

FILES = "https://data.binance.vision/data/futures/um"
API = "https://fapi.binance.com/fapi/v1"
SECONDS = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600, "4h": 14400, "1d": 86400}
DAY = 86_400_000  # milliseconds


def midnight(day):
    t = dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc)
    return int(t.timestamp()) * 1000


def table(url):
    """The rows of one zip file, or nothing when Binance has no such file."""
    try:
        raw = urllib.request.urlopen(url, timeout=60).read()
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return []
        raise
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        text = z.read(z.namelist()[0]).decode()
    return [row for row in csv.reader(io.StringIO(text)) if row and row[0].isdigit()]


def bars(symbol, first, last, interval="1h", kind="klines"):
    """All bars from first to last: monthly files, then daily files, then the API.
    kind: klines, premiumIndexKlines, markPriceKlines or indexPriceKlines."""
    name = f"{symbol}/{interval}/{symbol}-{interval}"
    step, out, source = SECONDS[interval] * 1000, {}, {}

    def take(rows, where):
        for row in rows:
            t = int(row[0])
            if t not in out:
                out[t], source[t] = row, where

    month = first.replace(day=1)
    while month <= last:
        take(table(f"{FILES}/monthly/{kind}/{name}-{month:%Y-%m}.zip"), "monthly")
        month = (month + dt.timedelta(days=32)).replace(day=1)
    for n in range((last - first).days + 1):
        day = first + dt.timedelta(days=n)
        start = midnight(day)
        want = range(start, start + DAY, step)
        if any(t not in out for t in want):
            take(table(f"{FILES}/daily/{kind}/{name}-{day}.zip"), "daily")
        if any(t not in out for t in want):
            who = "pair" if kind == "indexPriceKlines" else "symbol"
            url = (f"{API}/{kind}?{who}={symbol}&interval={interval}"
                   f"&startTime={start}&endTime={start + DAY - 1}&limit=1500")
            take(json.load(urllib.request.urlopen(url, timeout=60)), "api")
    keep = sorted(t for t in out if midnight(first) <= t < midnight(last) + DAY)
    return [out[t] for t in keep], [source[t] for t in keep]


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    symbol, first, last = sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3])
    rows, source = bars(symbol, first, last, *sys.argv[4:6])
    csv.writer(sys.stdout, lineterminator="\n").writerows([*row, where] for row, where in zip(rows, source))
    print(len(rows), "bars:", {s: source.count(s) for s in sorted(set(source))}, file=sys.stderr)
    empty = sum(float(row[7]) == 0 for row in rows)
    if empty and (len(sys.argv) < 6 or sys.argv[5] == "klines"):
        print(empty, "bars without a trade: a gap of another kind, or the contract has ended", file=sys.stderr)
