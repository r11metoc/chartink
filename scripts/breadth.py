"""Market breadth (Stockbee Market Monitor style) and the bot's buy gate.

t40 = % of stocks above their 40-day simple average (a T2108-like reading),
up4 / dn4 = stocks up / down 4% or more on more volume than the day before.
Universe: data/breadth_universe.txt (1,727 NSE stocks), counted only when
the close is above 20 and the 20-day average volume is at least 50,000.

Gate (7 Dec 2026): no new buys on a signal whose signal day had t40 below
GATE_T40. Backtest 2019-26, Bullish_Scanner_ + 63_30_daily_, 15 slots,
median of 10 orderings: 44.0% a year vs 42.5%, worst fall -17.9% vs -25.3%.
Signals under the line did worse in both halves (Bullish +3.3% vs +7.8% a
trade in 2019-22, +3.1% vs +5.1% in 2023-26). Breadth is not used to sell:
every 'sell on bad breadth' rule tested did worse.
History before live use: data/breadth_history.csv (same universe and rules).
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
UNIVERSE = DATA / "breadth_universe.txt"
SEED = DATA / "breadth_history.csv"
GATE_T40 = 40.0
GATE_FROM = "2026-12-07"   # signal days from here on; earlier paper trades stay as they were
FETCH_DAYS = 120          # calendar days: enough for a 40-session average
MIN_PRICE = 20.0
MIN_AVG_VOLUME = 50_000
MARKET_CLOSE = (15, 30)

SCHEMA = """CREATE TABLE IF NOT EXISTS breadth (
    date TEXT PRIMARY KEY, n INTEGER, t40 REAL, up4 INTEGER, dn4 INTEGER)"""


def compute(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Daily breadth from symbol -> OHLCV frames. Columns n, t40, up4, dn4."""
    if not frames:
        return pd.DataFrame(columns=["n", "t40", "up4", "dn4"])
    c = pd.DataFrame({s: f["Close"] for s, f in frames.items()}).sort_index()
    v = pd.DataFrame({s: f["Volume"] for s, f in frames.items()}).reindex(c.index)
    liq = (c > MIN_PRICE) & (v.rolling(20, min_periods=20).mean() >= MIN_AVG_VOLUME)
    above = (c > c.rolling(40, min_periods=40).mean()) & liq
    n = liq.sum(axis=1)
    up = ((c >= c.shift(1) * 1.04) & (v > v.shift(1)) & liq).sum(axis=1)
    dn = ((c <= c.shift(1) * 0.96) & (v > v.shift(1)) & liq).sum(axis=1)
    out = pd.DataFrame({"n": n, "t40": (100 * above.sum(axis=1) / n.where(n > 0)).round(1),
                        "up4": up, "dn4": dn})
    # Only days where most stocks already have a 40-day average (else t40 reads low).
    ready = c.rolling(40, min_periods=40).mean().notna().sum(axis=1) >= 0.5 * c.notna().sum(axis=1)
    return out[(n > 0) & ready]


def ensure(conn) -> None:
    conn.execute(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM breadth").fetchone()[0] == 0 and SEED.exists():
        seed = pd.read_csv(SEED)
        conn.executemany("INSERT OR IGNORE INTO breadth VALUES (?,?,?,?,?)",
                         [(r.date, int(r.n), float(r.t40), int(r.up4), int(r.dn4)) for r in seed.itertuples()])
    conn.commit()


def history(conn) -> pd.DataFrame:
    ensure(conn)
    df = pd.read_sql_query("SELECT * FROM breadth ORDER BY date", conn)
    df.index = pd.to_datetime(df.pop("date"))
    return df


def update(conn, now: datetime, fetch=None) -> int:
    """Add completed days that are missing. Returns rows written."""
    ensure(conn)
    last = conn.execute("SELECT MAX(date) FROM breadth").fetchone()[0]
    done_day = now.date() if (now.hour, now.minute) >= MARKET_CLOSE else now.date() - timedelta(days=1)
    while done_day.weekday() >= 5:
        done_day -= timedelta(days=1)
    if last and last >= done_day.isoformat():
        return 0   # already up to date: skip the 1,700-stock download
    if fetch is None:
        from market_data import fetch_daily as fetch
    symbols = [s.strip() for s in UNIVERSE.read_text().split() if s.strip()]
    start = (now.date() - timedelta(days=FETCH_DAYS)).isoformat()
    frames = fetch(symbols, start)
    b = compute(frames)
    today = pd.Timestamp(now.date())
    if (now.hour, now.minute) < MARKET_CLOSE:
        b = b[b.index < today]   # today's candle is not complete yet
    rows = [(d.date().isoformat(), int(r.n), float(r.t40), int(r.up4), int(r.dn4))
            for d, r in b.iterrows() if r.n >= 0.5 * b["n"].max()]  # skip thin days (holidays, partial data)
    conn.executemany("INSERT OR REPLACE INTO breadth VALUES (?,?,?,?,?)", rows)
    conn.commit()
    return len(rows)


def t40_on(hist: pd.DataFrame, day) -> float | None:
    """t40 on a signal day (the last reading on or before it, at most 3 days old)."""
    if hist is None or hist.empty:
        return None
    day = pd.Timestamp(day)
    h = hist[hist.index <= day]
    if h.empty or (day - h.index[-1]).days > 3:
        return None
    return float(h["t40"].iloc[-1])


def gate_reason(t40: float | None, day=None) -> str | None:
    """Why a buy is blocked, or None when it may go ahead (no reading = allowed)."""
    if day is not None and pd.Timestamp(day) < pd.Timestamp(GATE_FROM):
        return None
    if t40 is None or t40 >= GATE_T40:
        return None
    return (f"weak market: only {t40:.0f}% of stocks were above their 40-day average "
            f"on the signal day (buys need {GATE_T40:.0f}%)")


def view(hist: pd.DataFrame, days: int = 120) -> dict | None:
    """For the app: the latest reading, the gate, and recent history."""
    if hist is None or hist.empty:
        return None
    h = hist.tail(days)
    last = h.iloc[-1]
    s10 = hist.tail(10)
    r10 = float(s10["up4"].sum() / s10["dn4"].sum()) if s10["dn4"].sum() else None
    return {"date": h.index[-1].date().isoformat(), "t40": float(last.t40), "up4": int(last.up4),
            "dn4": int(last.dn4), "r10": None if r10 is None else round(r10, 2), "gate": GATE_T40,
            "open": bool(last.t40 >= GATE_T40),
            "hist": {"d": [x.date().isoformat() for x in h.index], "t40": [float(x) for x in h["t40"]]}}


def main() -> None:
    import db
    from slot_gate import IST
    conn = db.connect()
    n = update(conn, datetime.now(IST))
    v = view(history(conn))
    print(f"Breadth: {n} day(s) written; latest {v['date']} t40 {v['t40']}% "
          f"({'buys allowed' if v['open'] else 'buys paused'})" if v else "Breadth: no data")


if __name__ == "__main__":
    main()
