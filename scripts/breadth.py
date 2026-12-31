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

Stockbee Market Monitor (8 Dec 2026): Chartink's own widget on dashboard
45863 (4% bull/bear, 5- and 10-day ratios, Q25, M25, M50, 34/13) is stored
each scan (table `monitor`) and read into a plain-language market reading for
the app. Display only: in the 3-scanner backtest (2019-26, median of 10
orderings) gating on the 10-day ratio >= 1 gave 48.5%/yr, worst fall -16.1%,
and t40 >= 40 together with it 47.2%, -15.8%, against 44.8%, -16.5% for the
live t40 line - inside the run-to-run spread, so the gate stays t40.

New highs vs new lows and RS rating (9 Dec 2026, idea from the Breadth Ledger
at markets.manasarora.com). From the same daily download (now ~15 months):
- hilo: per day, liquid stocks making a new 1-month / 6-month / 52-week high
  (today's high above the prior 21 / 126 / 252 sessions' highs) or low.
- mbm: % of liquid stocks above their 10-day and 50-day averages (the two
  lines of Chartink's 'MBM 2.0' widget), with a one-line reading.
- rs: RS rating 1-99 per stock (MarketSmith style: 12-month performance, the
  latest quarter weighted double), ranked within the liquid universe.
Display only. Backtest (3 scanners, 2019-26): higher-RS signals earned more
(+9.9% a trade in the top fifth vs +4.3% in the bottom), but ordering same-day
buys by RS (48.9%/yr, worst fall -15.6%) or skipping RS < 70 (47.1%, -15.0%)
deepened the worst fall vs 46.8%, -13.2%, so it is not a buy rule.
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
FETCH_DAYS = 460          # calendar days: 252-session highs/lows and RS, plus 60 days of history
MIN_PRICE = 20.0
MIN_AVG_VOLUME = 50_000
MARKET_CLOSE = (15, 30)

HILO_SCHEMA = """CREATE TABLE IF NOT EXISTS hilo (
    date TEXT PRIMARY KEY, n INTEGER, h1m INTEGER, l1m INTEGER, h6m INTEGER, l6m INTEGER,
    h52 INTEGER, l52 INTEGER)"""
EWI_SCHEMA = "CREATE TABLE IF NOT EXISTS ewindex (date TEXT PRIMARY KEY, level REAL)"
HI52_SCHEMA = "CREATE TABLE IF NOT EXISTS hi52 (symbol TEXT PRIMARY KEY, pct REAL, day TEXT)"
RS_SCHEMA = """CREATE TABLE IF NOT EXISTS rs (symbol TEXT PRIMARY KEY, rating INTEGER, date TEXT)"""
META_SCHEMA = """CREATE TABLE IF NOT EXISTS breadth_meta (key TEXT PRIMARY KEY, value TEXT)"""
MBM_SCHEMA = """CREATE TABLE IF NOT EXISTS mbm (date TEXT PRIMARY KEY, t10 REAL, t50 REAL)"""
HILO_SPANS = {"1m": 21, "6m": 126, "52": 252}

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


MONITOR_SCHEMA = """CREATE TABLE IF NOT EXISTS monitor (
    date TEXT PRIMARY KEY, up4 INTEGER, dn4 INTEGER, r5 REAL, r10 REAL,
    q25b INTEGER, q25s INTEGER, m25b INTEGER, m25s INTEGER, m50b INTEGER, m50s INTEGER,
    b3413 INTEGER, s3413 INTEGER, t2108 REAL)"""
# Essential columns (the reading needs them). 8 Dec 2026 the widget was cut to six
# columns, one job each: 4% bull / 4% bear (today's thrust or selling), 10-day ratio
# (short-term momentum), Q25 bull / bear (longer trend) and T2108 % (market level).
# Dropped as repeats (Spearman, 2019-26): 34/13 net vs T2108 0.87, 5-day vs 10-day
# ratio 0.74, M25 / M50 unused. They are still stored if they come back.
MONITOR_COLS = {"4% bull": "up4", "4% bear": "dn4", "10-day ratio": "r10",
                "Q25 bull": "q25b", "Q25 bear": "q25s"}
MONITOR_OPTIONAL = {"T2108 %": "t2108", "5-day ratio": "r5", "34/13 bull": "b3413", "34/13 bear": "s3413",
                    "M25 bull": "m25b", "M25 bear": "m25s", "M50 bull": "m50b", "M50 bear": "m50s"}
_MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug",
                                       "sep", "oct", "nov", "dec"], 1)}


def parse_monitor_date(s: str) -> str | None:
    """'7th Dec'26' -> '2026-12-07'."""
    import re
    m = re.match(r"\s*(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})[a-z]*\W*(\d{2,4})", s or "")
    if not m or m.group(2).lower() not in _MONTHS:
        return None
    y = int(m.group(3))
    y = y + 2000 if y < 100 else y
    try:
        return date(y, _MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    except ValueError:
        return None


def _num(x):
    try:
        return float(str(x).replace(",", "").strip())
    except ValueError:
        return None


def save_monitor(conn, rows: list[dict]) -> int:
    """Store Market Monitor rows (header -> cell). Later scans overwrite the same day."""
    conn.execute(MONITOR_SCHEMA)
    out = []
    for r in rows or []:
        d = parse_monitor_date(r.get("Date", ""))
        if not d:
            continue
        vals = [_num(r.get(k)) for k in MONITOR_COLS]
        if any(v is None for v in vals):
            continue
        out.append((d, *vals, *[_num(r.get(k)) for k in MONITOR_OPTIONAL]))
    cols = ["date", *MONITOR_COLS.values(), *MONITOR_OPTIONAL.values()]
    conn.executemany(f"INSERT OR REPLACE INTO monitor ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", out)
    conn.commit()
    return len(out)


def monitor_history(conn) -> pd.DataFrame:
    conn.execute(MONITOR_SCHEMA)
    df = pd.read_sql_query("SELECT * FROM monitor ORDER BY date", conn)
    df.index = pd.to_datetime(df.pop("date"))
    return df


def read_monitor(m: pd.DataFrame) -> dict | None:
    """Crisp reading of the latest Market Monitor day: a label, one action line,
    and the three checks behind it (market level, momentum, longer trend)."""
    if m is None or m.empty:
        return None
    x = m.iloc[-1]
    t2108 = None if pd.isna(x.get("t2108")) else float(x.t2108)
    checks = []
    if t2108 is not None:
        checks.append((t2108 >= GATE_T40, f"T2108 {t2108:.0f}%: {'enough' if t2108 >= GATE_T40 else 'too few'} stocks above their 40-day average"))
    checks.append((x.r10 >= 1, f"10-day ratio {x.r10:g}: {'more 4% jumps than 4% drops' if x.r10 >= 1 else 'more 4% drops than 4% jumps'}"))
    checks.append((x.q25b > x.q25s, f"Q25 {int(x.q25b)} up vs {int(x.q25s)} down: longer trend {'up' if x.q25b > x.q25s else 'down'}"))
    score, top = sum(ok for ok, _ in checks), len(checks)
    if (t2108 is not None and t2108 < 20) or x.r10 < 0.5:
        label, action = "Washout", "Selling looks exhausted: don't panic-sell, get the watchlist ready - rebounds often start here."
    elif x.dn4 >= 300:
        label, action = "Heavy selling", f"{int(x.dn4)} stocks fell 4%+ today: wait a day before new buys."
    elif t2108 is not None and t2108 > 70:
        label, action = "Stretched", "Most stocks are already up: don't chase, expect pullbacks."
    elif score == top:
        label, action = "Strong", "Good conditions for new buys."
    elif score >= top - 1:
        label, action = "Healthy", "Normal buying."
    elif score >= 1:
        label, action = "Weak", "Be selective: fewer, stronger setups."
    else:
        label, action = "Defensive", "Avoid new buys until breadth improves."
    notes = [n for _, n in checks]
    if x.up4 >= 300:
        notes.append(f"breadth thrust: {int(x.up4)} stocks up 4%+ in one day")
    return {"date": m.index[-1].date().isoformat(), "label": label, "action": action,
            "score": int(score), "max": top, "notes": notes, "checks": [bool(ok) for ok, _ in checks],
            "up4": int(x.up4), "dn4": int(x.dn4), "r10": float(x.r10),
            "q25b": int(x.q25b), "q25s": int(x.q25s), "t2108": t2108,
            "hist": {"d": [d.date().isoformat() for d in m.index[-60:]], "r10": [float(v) for v in m.r10.tail(60)]}}


def _frames_to_panels(frames: dict[str, pd.DataFrame]):
    c = pd.DataFrame({s: f["Close"] for s, f in frames.items()}).sort_index()
    h = pd.DataFrame({s: f["High"] for s, f in frames.items()}).reindex(c.index)
    lo = pd.DataFrame({s: f["Low"] for s, f in frames.items()}).reindex(c.index)
    v = pd.DataFrame({s: f["Volume"] for s, f in frames.items()}).reindex(c.index)
    liq = (c > MIN_PRICE) & (v.rolling(20, min_periods=20).mean() >= MIN_AVG_VOLUME)
    return c, h, lo, liq


def compute_hilo(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Per day: liquid stocks at a new 1m / 6m / 52-week high or low (intraday).
    Only days where most stocks have the full 52-week history."""
    if not frames:
        return pd.DataFrame()
    c, h, lo, liq = _frames_to_panels(frames)
    out = {"n": liq.sum(axis=1)}
    for k, n in HILO_SPANS.items():
        out[f"h{k}"] = ((h > h.shift(1).rolling(n, min_periods=n).max()) & liq).sum(axis=1)
        out[f"l{k}"] = ((lo < lo.shift(1).rolling(n, min_periods=n).min()) & liq).sum(axis=1)
    d = pd.DataFrame(out)
    ready = h.shift(1).rolling(252, min_periods=252).max().notna().sum(axis=1) >= 0.5 * c.notna().sum(axis=1)
    return d[(d["n"] > 0) & ready]


def compute_mbm(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """MBM-style magnitude: % of liquid stocks above their 10-day and 50-day
    simple averages, per day (as Chartink's 'MBM 2.0' widget draws)."""
    if not frames:
        return pd.DataFrame(columns=["t10", "t50"])
    c, _, _, liq = _frames_to_panels(frames)
    n = liq.sum(axis=1)
    out = pd.DataFrame({k: (100 * ((c > c.rolling(w, min_periods=w).mean()) & liq).sum(axis=1) / n.where(n > 0)).round(1)
                        for k, w in (("t10", 10), ("t50", 50))})
    ready = c.rolling(50, min_periods=50).mean().notna().sum(axis=1) >= 0.5 * c.notna().sum(axis=1)
    return out[(n > 0) & ready].dropna()


def read_mbm(m: pd.DataFrame) -> dict | None:
    """One reading of the two MBM lines (fast = above 10-day, slow = above 50-day)."""
    if m is None or len(m) < 6:
        return None
    f, s = m["t10"], m["t50"]
    f0, s0 = float(f.iloc[-1]), float(s.iloc[-1])
    crossed_up = any(f.iloc[i] > s.iloc[i] and f.iloc[i - 1] <= s.iloc[i - 1] for i in range(-5, 0))
    drop5 = float(f.iloc[-6]) - f0
    if f0 < 20 and s0 < 25:
        label, action = "Washout", "Almost everything has been sold: don't panic-sell, get the watchlist ready."
    elif crossed_up and s0 < 45:
        label, action = "Rebound starting", "The fast line crossed above the slow one from low levels: new buys are fine again."
    elif f0 > 80:
        label, action = "Overheated", "Most stocks are stretched above their 10-day average: don't chase, expect a pullback."
    elif drop5 >= 20 and s0 >= 55:
        label, action = "Pullback in an uptrend", "A short dip while the trend holds: usually a dip, not a trend change."
    elif f0 >= s0 and s0 >= 50:
        label, action = "Healthy uptrend", "Short- and medium-term breadth both positive: normal buying."
    elif f0 < s0 and s0 < 40:
        label, action = "Weak", "Fewer stocks above both averages: be selective."
    else:
        label, action = "Neutral", "No extreme either way: trade normally."
    return {"label": label, "action": action, "t10": round(f0, 1), "t50": round(s0, 1)}


def view_mbm(conn, days: int = 120) -> dict | None:
    ensure(conn)
    d = pd.read_sql_query("SELECT * FROM mbm ORDER BY date", conn)
    if d.empty:
        return None
    r = read_mbm(d.set_index("date"))
    d = d.tail(days)
    return {"date": d["date"].iloc[-1], **(r or {}),
            "hist": {"d": d["date"].tolist(), "t10": d["t10"].tolist(), "t50": d["t50"].tolist()}}


def compute_rs(frames: dict[str, pd.DataFrame]) -> pd.Series:
    """RS rating 1-99 on the last day: 0.4 x latest quarter + 0.2 x each of the
    three before it (63-session quarters), ranked across liquid stocks."""
    if not frames:
        return pd.Series(dtype=float)
    c, _, _, liq = _frames_to_panels(frames)
    c = c.ffill()
    q = lambda a, b: c.shift(a) / c.shift(b) - 1  # noqa: E731
    raw = (0.4 * q(0, 63) + 0.2 * q(63, 126) + 0.2 * q(126, 189) + 0.2 * q(189, 252)).iloc[-1]
    raw = raw[liq.iloc[-1].fillna(False).astype(bool)].dropna()
    if raw.empty:
        return raw
    return (raw.rank(pct=True) * 98 + 1).round().astype(int)


def compute_hi52(frames: dict[str, pd.DataFrame]) -> pd.Series:
    """% below the 52-week (250-session) high on the last day, liquid stocks
    only (0 = at the high). Display only: a 'within 20% of the high' filter
    did not hold up in the backtest (Dec 2026), so it never changes a buy."""
    if not frames:
        return pd.Series(dtype=float)
    c, h, _, liq = _frames_to_panels(frames)
    hi = h.rolling(250, min_periods=200).max().iloc[-1]
    pct = (c.ffill().iloc[-1] / hi - 1) * 100
    return pct[liq.iloc[-1].fillna(False).astype(bool)].dropna().clip(upper=0).round(1)


def compute_ewi(frames: dict[str, pd.DataFrame]) -> pd.Series:
    """Equal-weight index of the liquid universe (~1,700 NSE stocks): the
    average daily return, each day clipped to +-20%, chained from 100.
    It moves closely with the Smallcap index and is the index the Dec 2026
    backtest used. Display only."""
    if not frames:
        return pd.Series(dtype=float)
    c, _, _, liq = _frames_to_panels(frames)
    r = (c / c.shift(1) - 1).where(liq.shift(1).fillna(False).astype(bool)).clip(-0.2, 0.2)
    n = r.notna().sum(axis=1)
    daily = r.mean(axis=1).where(n >= 0.5 * n.max())
    return (100 * (1 + daily.dropna()).cumprod()).round(3)


def ewi_closes(conn) -> list[float]:
    ensure(conn)
    return [v for (v,) in conn.execute("SELECT level FROM ewindex ORDER BY date")]


def hi52_map(conn, symbols=None) -> dict[str, float]:
    """symbol -> % below the 52-week high, from the last download."""
    ensure(conn)
    m = {s: float(p) for s, p in conn.execute("SELECT symbol, pct FROM hi52")}
    return m if symbols is None else {s: m[s] for s in symbols if s in m}


def ensure(conn) -> None:
    conn.execute(HILO_SCHEMA)
    conn.execute(RS_SCHEMA)
    conn.execute(HI52_SCHEMA)
    conn.execute(EWI_SCHEMA)
    conn.execute(META_SCHEMA)
    conn.execute(MBM_SCHEMA)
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
    extras = conn.execute("SELECT value FROM breadth_meta WHERE key = 'extras_day'").fetchone()
    extras_done = bool(extras) and extras[0] >= done_day.isoformat()
    if last and last >= done_day.isoformat() and extras_done:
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
    try:  # display extras: never block the breadth gate
        hl = compute_hilo(frames)
        hl = hl[hl.index < today] if (now.hour, now.minute) < MARKET_CLOSE else hl
        hl = hl[hl["n"] >= 0.5 * hl["n"].max()] if not hl.empty else hl
        conn.executemany("INSERT OR REPLACE INTO hilo VALUES (?,?,?,?,?,?,?,?)",
                         [(d.date().isoformat(), *[int(x) for x in r]) for d, r in
                          hl[["n", "h1m", "l1m", "h6m", "l6m", "h52", "l52"]].iterrows()])
        mb = compute_mbm(frames)
        mb = mb[mb.index < today] if (now.hour, now.minute) < MARKET_CLOSE else mb
        conn.executemany("INSERT OR REPLACE INTO mbm VALUES (?,?,?)",
                         [(d.date().isoformat(), float(r.t10), float(r.t50)) for d, r in mb.iterrows()])
        rs = compute_rs({s: f[f.index < today] if (now.hour, now.minute) < MARKET_CLOSE else f
                         for s, f in frames.items()})
        if len(rs):
            conn.execute("DELETE FROM rs")
            conn.executemany("INSERT INTO rs VALUES (?,?,?)",
                             [(s, int(v), done_day.isoformat()) for s, v in rs.items()])
        ew = compute_ewi({s: f[f.index < today] if (now.hour, now.minute) < MARKET_CLOSE else f
                          for s, f in frames.items()})
        if len(ew):
            conn.execute("DELETE FROM ewindex")
            conn.executemany("INSERT INTO ewindex VALUES (?,?)", [(d.date().isoformat(), float(v)) for d, v in ew.items()])
        hi = compute_hi52({s: f[f.index < today] if (now.hour, now.minute) < MARKET_CLOSE else f
                           for s, f in frames.items()})
        if len(hi):
            conn.execute("DELETE FROM hi52")
            conn.executemany("INSERT INTO hi52 VALUES (?,?,?)",
                             [(s, float(v), done_day.isoformat()) for s, v in hi.items()])
    except Exception as e:
        print(f"  highs/lows or RS not updated: {e}")
    # tried once for this day, so later scans skip the download either way
    conn.execute("INSERT OR REPLACE INTO breadth_meta VALUES ('extras_day', ?)", (done_day.isoformat(),))
    conn.commit()
    return len(rows)


def view_hilo(conn, days: int = 60) -> dict | None:
    """Today's new highs vs new lows and the last `days` sessions for the heatmap.
    Day score = (1-month highs - 1-month lows) / tracked stocks, in %."""
    ensure(conn)
    d = pd.read_sql_query("SELECT * FROM hilo ORDER BY date", conn).tail(days)
    if d.empty:
        return None
    x = d.iloc[-1]
    score = ((d["h1m"] - d["l1m"]) / d["n"] * 100).round(1)
    return {"date": x["date"], "n": int(x["n"]),
            "rows": [{"span": lbl, "highs": int(x[f"h{k}"]), "lows": int(x[f"l{k}"])}
                     for k, lbl in (("1m", "1 month"), ("6m", "6 months"), ("52", "52 weeks"))],
            "heat": {"d": d["date"].tolist(), "score": score.tolist(),
                     "h52": d["h52"].astype(int).tolist(), "l52": d["l52"].astype(int).tolist()}}


def rs_map(conn, symbols=None) -> dict[str, int]:
    """symbol -> RS rating (1-99) from the last download."""
    ensure(conn)
    rows = conn.execute("SELECT symbol, rating FROM rs").fetchall()
    m = {s: int(r) for s, r in rows}
    return m if symbols is None else {s: m[s] for s in symbols if s in m}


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


def view_all(conn) -> dict | None:
    """The app's breadth card: own t40 gate plus Chartink's Market Monitor reading."""
    v = view(history(conn))
    try:
        mm = read_monitor(monitor_history(conn))
    except Exception:
        mm = None
    if v is None and mm is None:
        return None
    v = dict(v) if v else {"t40": None}
    v["monitor"] = mm
    return v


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
