"""Write site/data.json for the web dashboard (site/index.html).

Three views:
  scanners   every stock on each scanner in the latest scan, BUY/HOLD vs trigger
  breakouts  every trigger in the last WINDOW_DAYS with its move since then,
             using daily prices (refresh_prices.py) when available, else the
             last scan price
  sectors    backtest picks per sector, last 7 and 30 days
  dip        the live breakout rule: buy list, holdings, sales (dipzone.py)
  performance  backtest of buying on the alerts (data/model/performance.json)
  matrix       the scanner stocks ranked on the investment matrix (matrix.py),
             pass/fail only
  ml           the ML ranker's status and walk-forward test (data/model/ranker.json)
  sector_momentum
             all scanners combined: distinct stocks picked per sector in the
             last 2 weeks vs the 2 before, scanners agreeing, average move
             since pick, and weekly counts for a sparkline
"""

from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import breadth
import db
import dipzone
import fundamental_scan
import health
import live_signals
import market
import matrix
import screener_screens
from live_signals import live_hit_date
from notify import _col, _num, _price
from slot_gate import IST, SLOTS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "data.json"
WINDOW_DAYS = 90
MOMENTUM_DAYS = 14
WEEKS = 8
UNCLASSIFIED = "Unclassified"
CHART_DAYS = 90       # sessions of closes per stock for the app's stock pop-up
# Chartink's industry text -> the backtest exports' sector names, for live
# triggers on stocks the exports don't know (first match wins).
INDUSTRY_SECTOR = [("bank", "Bank"), ("pharma", "Healthcare"), ("hospital", "Healthcare"), ("health", "Healthcare"),
                   ("auto", "Auto"), ("tyre", "Auto"), ("software", "I.T"), ("it ", "I.T"), ("computer", "I.T"),
                   ("steel", "Metals & Mining"), ("metal", "Metals & Mining"), ("mining", "Metals & Mining"),
                   ("alumin", "Metals & Mining"), ("chemical", "Chemicals"), ("fertil", "Chemicals"),
                   ("textile", "Textiles"), ("power", "Power & Utilities"), ("finance", "Financials"),
                   ("nbfc", "Financials"), ("broking", "Financials"), ("insurance", "Financials"),
                   ("asset management", "Financials"), ("exchange", "Financials"), ("defence", "Aerospace & Defence"),
                   ("aero", "Aerospace & Defence"), ("oil", "Energy"), ("gas", "Energy"), ("refiner", "Energy"),
                   ("cement", "Building Materials"), ("construction", "Realty"), ("realty", "Realty"),
                   ("real estate", "Realty"), ("engineering", "Industrials"), ("capital goods", "Industrials"),
                   ("electric", "Industrials"), ("cable", "Industrials"), ("hotel", "Services"),
                   ("media", "Media"), ("entertainment", "Media"), ("breweries", "FMCG"), ("cigarette", "FMCG"),
                   ("food", "FMCG"), ("tea", "FMCG"), ("sugar", "FMCG"), ("personal care", "FMCG"),
                   ("retail", "Consumer Discretionary"), ("consumer", "Consumer Discretionary"),
                   ("logistic", "Transportation"), ("shipping", "Transportation"), ("airline", "Transportation")]


def sector_from_industry(industry: str | None) -> str:
    ind = (industry or "").strip().lower()
    for key, sector in INDUSTRY_SECTOR:
        if key in ind + " ":
            return sector
    return ind[:1].upper() + ind[1:] if ind else UNCLASSIFIED


def _ist(iso: str) -> datetime:
    return datetime.fromisoformat(iso).astimezone(IST)


def _pct(a: float | None, b: float | None) -> float | None:
    return round((b - a) / a * 100, 2) if a and b is not None else None


def trigger_info(conn, scanner: str, symbol: str) -> tuple[dict | None, str | None]:
    """(trigger row, when) - latest breakout, else the first time it was seen."""
    r = conn.execute(
        "SELECT row_json, detected_at FROM breakouts WHERE scanner_name = ? AND symbol = ? "
        "ORDER BY detected_at DESC LIMIT 1", (scanner, symbol)).fetchone()
    if r is None:
        r = conn.execute(
            "SELECT res.row_json, runs.run_at FROM results res JOIN runs ON runs.id = res.run_id "
            "WHERE res.scanner_name = ? AND res.symbol = ? ORDER BY res.run_id LIMIT 1",
            (scanner, symbol)).fetchone()
    return (db._load_row(r[0]), r[1]) if r else (None, None)


def scanners_view(conn, latest_run: int, triggers: dict | None = None) -> list[dict]:
    names = set(db.distinct_backtest_scanners(conn))
    names |= {n for (n,) in conn.execute("SELECT DISTINCT scanner_name FROM results WHERE run_id = ?", (latest_run,))}
    out = []
    for name in sorted(names):
        rows = []
        for symbol, row_json in conn.execute(
                "SELECT symbol, row_json FROM results WHERE run_id = ? AND scanner_name = ?", (latest_run, name)):
            row = db._load_row(row_json)
            trigger, when = trigger_info(conn, name, symbol)
            now, seen = _price(row), _price(trigger)
            trig = (triggers or {}).get((name, symbol), seen)  # signal candle's high
            chg = _pct(trig, now)
            rows.append({
                "symbol": symbol,
                "industry": _col(row, "industry"),
                "now": now,
                "day_chg": _num(_col(row, "%")),
                "trigger": trig,
                "seen": seen,
                "trigger_date": _ist(when).date().isoformat() if when else None,
                "chg": chg,
                "status": "BUY" if chg is not None and chg > 0 else "HOLD",
            })
        rows.sort(key=lambda r: r["chg"] if r["chg"] is not None else -1e9, reverse=True)
        out.append({"name": name, "rows": rows})
    return out


def breakouts_view(conn, latest_run: int, triggers: dict | None = None) -> list[dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=WINDOW_DAYS)).isoformat()
    on_scan = {(n, s) for n, s in conn.execute(
        "SELECT scanner_name, symbol FROM results WHERE run_id = ?", (latest_run,))}
    out = []
    for e in db.breakouts_since(conn, since):
        name, symbol = e["scanner_name"], e["symbol"]
        seen = _price(e)
        trig = (triggers or {}).get((name, symbol), seen)  # signal candle's high
        when = _ist(e["detected_at"])
        bars = db.daily_prices_since(conn, symbol, when.date().isoformat())
        # Best/worst count from the next session: the trigger day's high or low
        # may have come before the stock triggered.
        after = [b for b in bars if b[0] > when.date().isoformat()]
        if bars:
            now, now_date = round(bars[-1][4], 2), bars[-1][0]
            best = max(b[2] for b in after) if after else None
            worst = min(b[3] for b in after) if after else None
            days = len(after)
        else:
            current = db.latest_row(conn, name, symbol)
            now, now_date = _price(current), None
            best = worst = None
            days = None
        chg = _pct(trig, now)
        out.append({
            "scanner": name,
            "symbol": symbol,
            "kind": e["kind"],
            "date": when.date().isoformat(),
            "detected_at": e["detected_at"],
            "time": when.strftime("%H:%M"),
            "trigger": trig,
            "seen": seen,
            "now": now,
            "now_date": now_date,
            "chg": chg,
            "best_chg": _pct(trig, best),
            "worst_chg": _pct(trig, worst),
            "days": days,
            "on_scan": (name, symbol) in on_scan,
            "status": "BUY" if chg is not None and chg > 0 else "HOLD",
        })
    return out


def stats_view(breakouts: list[dict]) -> list[dict]:
    by_scanner: dict[str, list[dict]] = {}
    for b in breakouts:
        if b["chg"] is not None:
            by_scanner.setdefault(b["scanner"], []).append(b)
    out = []
    for name, rows in sorted(by_scanner.items()):
        bests = [r["best_chg"] for r in rows if r["best_chg"] is not None]
        out.append({
            "scanner": name,
            "count": len(rows),
            "above": sum(1 for r in rows if r["chg"] > 0),
            "avg_chg": round(sum(r["chg"] for r in rows) / len(rows), 2),
            "avg_best": round(sum(bests) / len(bests), 2) if bests else None,
        })
    return out


def sectors_view(conn) -> dict:
    today = date.today()
    out = {}
    for name in db.distinct_backtest_scanners(conn):
        weekly = dict(db.sector_counts_since(conn, name, (today - timedelta(days=7)).isoformat()))
        monthly = dict(db.sector_counts_since(conn, name, (today - timedelta(days=30)).isoformat()))
        sectors = sorted(set(weekly) | set(monthly), key=lambda s: (-monthly.get(s, 0), -weekly.get(s, 0), s))[:5]
        out[name] = [[s, weekly.get(s, 0), monthly.get(s, 0)] for s in sectors]
    return out


def sector_momentum_view(conn, today: date) -> dict:
    """Picks = Chartink backtest hits plus the bot's own live triggers, each
    stock counted once per sector per window however many scanners or days
    picked it. Live triggers take their sector from the backtest data."""
    start = today - timedelta(days=7 * WEEKS - 1)
    sector_of = dict(conn.execute("SELECT symbol, sector FROM backtest_hits ORDER BY hit_date"))
    picks = [(d, sc, sym, sec or UNCLASSIFIED, None) for sc, sym, sec, d in conn.execute(
        "SELECT scanner_name, symbol, sector, hit_date FROM backtest_hits WHERE hit_date >= ?", (start.isoformat(),))]
    since = datetime.combine(start, datetime.min.time(), IST).isoformat()
    for e in db.breakouts_since(conn, since):
        picks.append((_ist(e["detected_at"]).date().isoformat(), e["scanner_name"], e["symbol"],
                      sector_of.get(e["symbol"]) or sector_from_industry(_col(e, "industry")), _price(e)))

    cur_from = (today - timedelta(days=MOMENTUM_DAYS - 1)).isoformat()
    prev_from = (today - timedelta(days=2 * MOMENTUM_DAYS - 1)).isoformat()
    week_starts = [(today - timedelta(days=7 * (WEEKS - i) - 1)).isoformat() for i in range(WEEKS)]

    def move_since(symbol: str, day: str, ref: float | None) -> float | None:
        bars = db.daily_prices_since(conn, symbol, day)
        if not bars:
            return None
        if ref is None and bars[0][0] == day:
            ref = bars[0][4]  # backtest hit: the close on the day it was picked
        return _pct(ref, bars[-1][4])

    by_sector: dict[str, list] = {}
    for p in picks:
        by_sector.setdefault(p[3], []).append(p)
    rows = []
    for sector, ps in by_sector.items():
        cur = {p[2] for p in ps if p[0] >= cur_from}
        prev = {p[2] for p in ps if prev_from <= p[0] < cur_from}
        if not cur and not prev:
            continue
        first_pick: dict[str, tuple] = {}
        for p in sorted(ps, key=lambda p: p[:3]):
            if p[0] >= prev_from:
                first_pick.setdefault(p[2], p)
        moves = [m for p in first_pick.values() if (m := move_since(p[2], p[0], p[4])) is not None]
        weekly = [len({p[2] for p in ps if week_starts[i] <= p[0] < (week_starts[i + 1] if i + 1 < WEEKS else "9999")})
                  for i in range(WEEKS)]
        recent = [p[2] for p in sorted(ps, key=lambda p: p[:3], reverse=True) if p[0] >= cur_from]
        stocks = []
        for p in sorted(first_pick.values(), key=lambda p: p[0], reverse=True):
            bars = db.daily_prices_since(conn, p[2], p[0])
            stocks.append({"symbol": p[2], "date": p[0], "recent": p[0] >= cur_from,
                           "scanners": sorted({q[1] for q in ps if q[2] == p[2] and q[0] >= prev_from}),
                           "now": round(bars[-1][4], 2) if bars else None, "move": move_since(p[2], p[0], p[4])})
        rows.append({
            "sector": sector,
            "cur": len(cur),
            "prev": len(prev),
            "scanners": sorted({p[1] for p in ps if p[0] >= cur_from}),
            "avg_move": round(sum(moves) / len(moves), 2) if moves else None,
            "moves_n": len(moves),
            "weekly": weekly,
            "recent": list(dict.fromkeys(recent))[:6],
            "stocks": stocks,
        })
    rows.sort(key=lambda r: (-r["cur"], -(r["cur"] - r["prev"]), r["sector"]))
    return {"as_of": today.isoformat(), "days": MOMENTUM_DAYS, "weeks": WEEKS,
            "scanner_count": len(db.distinct_backtest_scanners(conn)), "rows": rows}


def stocks_view(conn, symbols: set[str], sectors: dict | None = None) -> dict:
    """Closes of the last CHART_DAYS sessions for each stock the app shows, on
    one shared calendar (the Nifty's trading days), plus sector, cap tier and
    fundamentals, for the app's stock pop-up."""
    import fundamentals
    import track_record
    since = (date.today() - timedelta(days=int(CHART_DAYS * 1.6) + 10)).isoformat()
    cal = [r[0] for r in db.daily_prices_since(conn, "^NSEI", since)][-CHART_DAYS:]
    if not cal:
        return {"dates": [], "stocks": {}}
    pos = {d: i for i, d in enumerate(cal)}
    sector_of = dict(conn.execute("SELECT symbol, sector FROM backtest_hits WHERE sector != '' ORDER BY hit_date"))
    out = {}
    for sym in sorted(symbols):
        c = [None] * len(cal)
        for d, _o, _h, _l, cl in db.daily_prices_since(conn, sym, cal[0]):
            if d in pos:
                c[pos[d]] = round(cl, 2)
        out[sym] = {"c": c, "sector": sector_of.get(sym) or (sectors or {}).get(sym), "cap": track_record.tier_of(conn, sym),
                    "fund": dipzone._public_fund(fundamentals.check(sym))}
    return {"dates": cal, "stocks": out}


def _finite(x):
    """JSON has no Infinity/NaN (a rule with no target has target = inf):
    write them as null so browsers can read data.json."""
    if isinstance(x, float) and not math.isfinite(x):
        return None
    if isinstance(x, dict):
        return {k: _finite(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_finite(v) for v in x]
    return x


def _performance() -> dict | None:
    """Backtest of buying on the alerts (written by stock_outcomes.py)."""
    f = ROOT / "data" / "model" / "performance.json"
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    except ValueError:
        return None


def _ml() -> dict | None:
    """The ML ranker's status and test results for the ML page (no model numbers)."""
    import json
    import ranker
    try:  # shown even when trained on older features (it is unused until the next retrain)
        m = json.loads(ranker.MODEL_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return {k: m[k] for k in ("on", "trained_at", "trained_on", "from", "to", "weights", "test")}


def rule_outcome(states: list[dict]) -> dict[tuple[str, str], str]:
    """(scanner, symbol) -> what the paper book did with its latest signal."""
    held = {s["symbol"]: s for s in states if s.get("status") == "holding"}
    out = {}
    for s in states:
        st = s.get("status")
        if st == "duplicate":
            continue
        if s["symbol"] in held:
            h = held[s["symbol"]]
            txt = f"holding {h['ret']:+.1f}%" if h["scanner"] == s["scanner"] else f"holding (from {h['scanner']})"
        elif st in dipzone.CLOSED:
            txt = f"bought, sold {s['ret']:+.1f}% ({'stop-loss' if st == 'stop' else 'stop at the low under the ' + dipzone.EXIT_LABEL if st == 'average' else f'not +{dipzone.SLOW_MIN_PCT:g}% after {dipzone.SLOW_DAYS} sessions' if st == 'slow' else st})"
        elif st == "no slot":
            txt = "crossed, but " + ("already holding" if "holding" in s.get("why", "") else "no free slot")
        elif st == "skipped":
            txt = "skipped: " + s.get("why", "").split(":")[0]
        elif st == "waiting for breakout":
            txt = f"buy above {s.get('trigger', 0):.2f} (next {dipzone.ENTRY_DAYS} sessions)"
        elif st == "no breakout":
            txt = "didn't cross in time"
        elif st == "no prices yet":
            txt = "new: buy above its high after the close"
        else:
            continue
        out[(s["scanner"], s["symbol"])] = txt  # latest signal wins for the plain key
        out[(s["scanner"], s["symbol"], str(s["date"])[:10])] = txt
    return out


def _breadth(conn) -> dict | None:
    """Market breadth card (Stockbee style) and the buy gate."""
    try:
        return breadth.view_all(conn)
    except Exception as e:  # the app still builds without it
        print(f"  breadth view failed: {e}")
        return None


def _safe(f, what: str):
    try:
        return f()
    except Exception as e:  # the app still builds without it
        print(f"  {what} view failed: {e}")
        return None


def _streak() -> dict | None:
    """Cold-streak reading for the Market tab (streak.py)."""
    try:
        import streak
        pool = dipzone.LAST_STREAK.get("pool")
        return None if pool is None else streak.view(pool, datetime.now(IST).date())
    except Exception as e:  # the app still builds without it
        print(f"  streak view failed: {e}")
        return None


def main() -> int:
    conn = db.connect()
    latest_run, last_scan = conn.execute("SELECT id, run_at FROM runs ORDER BY id DESC LIMIT 1").fetchone()
    states = dipzone.live_states(conn)
    triggers = dipzone.trigger_map(states)
    breakouts = breakouts_view(conn, latest_run, triggers)
    outcome = rule_outcome(states)
    trig_on = {(s["scanner"], s["symbol"], str(s["date"])[:10]): float(s["trigger"])
               for s in states if s.get("trigger") is not None}
    for b in breakouts:
        # each row's own signal candle high (not the stock's latest signal)
        t = trig_on.get((b["scanner"], b["symbol"], live_hit_date(b["detected_at"])))
        if t is not None:
            b["trigger"] = round(t, 2)
            b["chg"] = _pct(b["trigger"], b["now"])
            b["status"] = "BUY" if b["chg"] is not None and b["chg"] > 0 else "HOLD"
        b["rule"] = outcome.get((b["scanner"], b["symbol"], live_hit_date(b["detected_at"])) if b.get("detected_at") else None) \
            or outcome.get((b["scanner"], b["symbol"]))
    scanners = scanners_view(conn, latest_run, triggers)
    momentum = sector_momentum_view(conn, datetime.now(IST).date())
    shown = ({b["symbol"] for b in breakouts} | {s["symbol"] for s in states if s.get("status") not in ("duplicate", None)}
             | {x["symbol"] for r in momentum["rows"] for x in r["stocks"]} | {r["symbol"] for g in scanners for r in g["rows"]})
    watch = sorted({s["symbol"] for s in states if s.get("status") in ("holding", "waiting for breakout", "no prices yet")}
                   | {r["symbol"] for g in scanners for r in g["rows"]})
    # The stocks update_fundamentals.py keeps figures for: every live signal.
    picked = {sym for _, _, sym, _ in live_signals._signals(conn, dipzone.START)}
    data = {
        "generated_at": datetime.now(IST).isoformat(timespec="minutes"),
        "last_scan": _ist(last_scan).isoformat(timespec="minutes"),
        "slots": list(SLOTS),
        "window_days": WINDOW_DAYS,
        "scanners": scanners,
        "breakouts": breakouts,
        "stats": stats_view(breakouts),
        "sectors": sectors_view(conn),
        "sector_momentum": momentum,
        "market": market.pulse(conn, momentum),
        "events": market.upcoming_results(conn, watch),
        "dip": dipzone.dashboard_view(states),
        "breadth": _breadth(conn),
        "streak": _streak(),
        "hilo": _safe(lambda: breadth.view_hilo(conn), "highs/lows"),
        "mbm": _safe(lambda: breadth.view_mbm(conn), "MBM"),
        "rs": _safe(lambda: breadth.rs_map(conn, shown), "RS ratings") or {},
        "hi52": _safe(lambda: breadth.hi52_map(conn, shown), "52-week high distance") or {},
        "screens": _safe(lambda: screener_screens.view(
            breadth.rs_map(conn), {r["symbol"] for g in scanners for r in g["rows"]},
            {s["symbol"] for s in states if s.get("status") == "holding"}), "Screener screens") or [],
        "performance": _performance(),
        "ml": _ml(),
        "matrix": _safe(lambda: matrix.view(conn, picked, breadth.rs_map(conn)), "Investment matrix"),
        "fundscan": fundamental_scan.view(),
        "health": health.checks(conn, states, last_scan, scanners),
        "prices": stocks_view(conn, shown, {x["symbol"]: r["sector"] for r in momentum["rows"] for x in r["stocks"]}),
    }
    conn.close()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(_finite(data), ensure_ascii=False, separators=(",", ":"), allow_nan=False),
                   encoding="utf-8")
    print(f"Wrote {OUT} ({len(breakouts)} breakouts, {sum(len(s['rows']) for s in data['scanners'])} on scanners)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
