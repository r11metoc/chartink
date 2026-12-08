"""Cold-streak buy pause: "never get bold when running cold" (Minervini).

When breakouts are working, buy. When they keep failing, stay in cash.
Measured on the bot's own signals: of the last WINDOW signal trades that have
closed (every scanner signal that passed the breadth gate, bought or not,
under the live rule), how many won? Below MIN_WIN, new buys pause; open
positions keep their normal exits. Signals skipped this way are still
followed on paper, so the count keeps moving and buys resume once
breakouts start working again.

Backtest 8 Dec 2026 (Ema30_63 + Power_Play + Dip_Watch exports, 2019-26,
breadth gate on, 15 slots, median of 5 orderings):
  breadth gate only        46.8% a year, worst fall -13.2% (unluckiest -22.1%)
  + pause below 35% of 20  46.1% a year, worst fall -11.3% (unluckiest -12.4%)
2019-22: worst fall -10.3% vs -20.7%; 2023-26: -11.0% vs -12.6%, 50.3% vs
44.7% a year. Last 15 / 25 trades gave similar results. Buys paused on about
22% of days (e.g. Jan-May 2022, Dec 2022-Mar 2023, Jun-Jul 2025).

History before live tracking: data/model/streak_trades.csv (backtest signal
trades, gate applied), rebuilt by the weekly retrain (stock_outcomes.py).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

WINDOW = 20
MIN_WIN = 0.35
GATE_FROM = "2026-12-09"   # signal days from here on; earlier paper trades stay as they were
POOL = Path(__file__).resolve().parent.parent / "data" / "model" / "streak_trades.csv"
COLS = ["hit_date", "exit_date", "ret"]


def load_pool(path: Path | None = None) -> pd.DataFrame:
    path = path or POOL
    if not path.exists():
        return pd.DataFrame(columns=COLS)
    d = pd.read_csv(path, parse_dates=["hit_date", "exit_date"])
    return d[COLS]


def save_pool(trades: pd.DataFrame, bhist: pd.DataFrame | None = None, path: Path | None = None) -> int:
    """Store backtest signal trades (hit_date, exit_date, ret) that passed the
    breadth gate on their signal day (no reading = kept)."""
    import breadth
    d = trades[["hit_date", "exit_date", "ret"] + [c for c in ("scanner", "symbol") if c in trades]].copy()
    if bhist is not None and not bhist.empty:
        t40 = d["hit_date"].map(lambda x: breadth.t40_on(bhist, x))
        d = d[t40.isna() | (t40 >= breadth.GATE_T40)]
    d.sort_values("exit_date").to_csv(path or POOL, index=False, date_format="%Y-%m-%d")
    return len(d)


def reading(pool: pd.DataFrame, day) -> dict | None:
    """Win rate of the last WINDOW signal trades closed on or before `day`."""
    day = pd.Timestamp(day)
    done = pool[pool["exit_date"] <= day].sort_values("exit_date").tail(WINDOW)
    if len(done) < WINDOW:
        return None
    won = int((done["ret"] > 0).sum())
    return {"won": won, "n": len(done), "rate": won / len(done), "avg": float(done["ret"].mean()),
            "cold": won / len(done) < MIN_WIN}


def gate_reason(r: dict | None, day=None) -> str | None:
    """Why a buy is blocked, or None (no reading = allowed)."""
    if day is not None and pd.Timestamp(day) < pd.Timestamp(GATE_FROM):
        return None
    if r is None or not r["cold"]:
        return None
    return (f"running cold: only {r['won']} of the last {r['n']} signal trades won "
            f"(buys need {MIN_WIN:.0%})")


def combined(states: list[dict], live_from: str) -> pd.DataFrame:
    """Backtest pool before live tracking + the live signal trades that closed."""
    live = [{"hit_date": pd.Timestamp(s["date"]), "exit_date": pd.Timestamp(s["exit_date"]), "ret": float(s["ret"])}
            for s in states if s.get("exit_date") is not None and s.get("ret") is not None
            and s.get("status") in ("target", "stop", "time", "average", "slow")]
    bt = load_pool()
    bt = bt[bt["hit_date"] < pd.Timestamp(live_from)]
    return pd.concat([bt, pd.DataFrame(live, columns=COLS)], ignore_index=True)


def view(pool: pd.DataFrame, today, days: int = 120) -> dict | None:
    """For the app: today's reading and the recent win-rate history."""
    r = reading(pool, today)
    if r is None:
        return None
    hist_days = pd.bdate_range(end=pd.Timestamp(today), periods=days)
    rates = [reading(pool, d) for d in hist_days]
    return {**{k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()},
            "window": WINDOW, "min": MIN_WIN,
            "hist": {"d": [d.date().isoformat() for d, x in zip(hist_days, rates) if x],
                     "rate": [round(x["rate"] * 100) for x in rates if x]}}
