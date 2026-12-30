"""Fetch daily prices from Yahoo Finance for every stock the dashboard tracks.

Tracked = triggered on any scanner in the last TRACK_DAYS, everything on a
scanner in the latest scan, backtest picks from the last BACKTEST_DAYS, and
the Nifty 50 / Nifty 500 indexes.
Scan prices alone go stale once a stock drops off its scanner; these daily
bars keep its performance current.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pandas as pd

import db
from dipzone import HISTORY_DAYS
from market_data import fetch_daily

TRACK_DAYS = 120
# Backtest picks feed the sector view's "average move since pick".
BACKTEST_DAYS = 120
# Nifty 50 for the market regime (50-day average), Nifty 500 for "vs index".
BENCHMARKS = ["^NSEI", "^CRSLDX", "^CNXSC", "^INDIAVIX"]  # + India VIX for the market pulse
BENCHMARK_DAYS = 420  # 200-day averages


def tracked_symbols(conn) -> tuple[list[str], str]:
    since = (datetime.now(timezone.utc) - timedelta(days=TRACK_DAYS)).isoformat()
    bt_since = (date.today() - timedelta(days=BACKTEST_DAYS)).isoformat()
    symbols = {s for (s,) in conn.execute("SELECT DISTINCT symbol FROM breakouts WHERE detected_at >= ?", (since,))}
    symbols |= {s for (s,) in conn.execute(
        "SELECT DISTINCT symbol FROM results WHERE run_id = (SELECT MAX(id) FROM runs)")}
    symbols |= {s for (s,) in conn.execute("SELECT DISTINCT symbol FROM backtest_hits WHERE hit_date >= ?", (bt_since,))}
    first = conn.execute("SELECT MIN(detected_at) FROM breakouts WHERE detected_at >= ?", (since,)).fetchone()[0]
    start = min(date.fromisoformat(first[:10]) if first else date.today(), date.fromisoformat(bt_since)) - timedelta(days=7)
    # A year more for the buy-the-dip rule's 52-week-high filter.
    start = start - timedelta(days=HISTORY_DAYS)
    return sorted(symbols), start.isoformat()


def main() -> int:
    conn = db.connect()
    symbols, start = tracked_symbols(conn)
    if not symbols:
        print("No tracked symbols.")
        return 0
    print(f"Fetching daily prices for {len(symbols)} symbols since {start}")
    end = (date.today() + timedelta(days=1)).isoformat()  # yfinance's end is exclusive
    fetched = fetch_daily(symbols, start, end)
    fetched.update(fetch_daily(BENCHMARKS, (date.today() - timedelta(days=BENCHMARK_DAYS)).isoformat(), end))
    for symbol, df in fetched.items():
        bars = [(d.date().isoformat(), float(r.Open), float(r.High), float(r.Low), float(r.Close),
                 None if pd.isna(r.Volume) else float(r.Volume))
                for d, r in df.iterrows()]
        db.save_daily_prices(conn, symbol, bars)
    conn.commit()
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
