"""Sell-rule and Nifty-trend lab for the bot (buy at the next open, 15 shared slots).

Usage: python nifty_lab.py [backtest_dir]      (default: the bot's data/backtest)

Every rule is run on all hits as the bot runs them: ₹10L, 15 slots shared,
one position per stock, 0.25% costs, the bot's filters. A rule counts as
BETTER than the current bot rule only if it earns more in BOTH 2019-22 and
2023-26 with a worst fall no more than 1 point deeper.

Sell rules (15% stop and 250-session limit unless stated)
  current      bot rule: close below the 30-day EMA, or not +3% after 15 sessions
  ema30        close below the 30-day EMA only (the rule before 27 Nov)
  siglow_c     current + sell on a CLOSE below the signal candle's low
  siglow_s     current, but the stop is the signal candle's low (intraday) instead of 15%
  ema20        close below the 20-day EMA, with the time-out
  ema20_only   close below the 20-day EMA, no time-out
Nifty 50 rules (on top of the current sell rule)
  nx_sell4     sell everything at the next open when Nifty closes >4% above its 50-day EMA
  nx_sell6     the same at >6%
  nrsi_sell    sell everything at the next open when Nifty's RSI(14) closes above 75
  nx_skip4     no new buys while Nifty is >4% above its 50-day EMA
  n200_skip    no new buys while Nifty is below its 200-day EMA
  n50_sell     sell everything at the next open when Nifty closes below its 50-day EMA
  n50_sell2    the same, but only after 2 closes in a row below it
  n50_sell3    the same, after 3 closes in a row
  n50_losers   when Nifty closes below its 50-day EMA, sell only the positions below their buy price
  n50_skip     keep holdings, but no new buys while Nifty is below its 50-day EMA
  n50_skip_los n50_skip + n50_losers

Also shows the same rules on the live period only (signals from 25 Sep 2026).
Writes reports/nifty_lab_<dir>.md.
"""

from __future__ import annotations

import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import breakout_sim as bs
import dipzone
import rule_lab as rl

ROOT = Path(__file__).resolve().parent.parent
COST = bs.COST_PCT
RULES = ["current", "ema30", "siglow_c", "siglow_s", "ema20", "ema20_only",
         "nx_sell4", "nx_sell6", "nrsi_sell", "nx_skip4", "n200_skip", "n50_sell",
         "n50_sell2", "n50_sell3", "n50_losers", "n50_skip", "n50_skip_los"]
HALVES = [("2019-01-01", "2023-01-01"), ("2023-01-01", "2100-01-01")]
LIVE_FROM = pd.Timestamp(dipzone.START)


def nifty_flags(nf: pd.DataFrame) -> pd.DataFrame:
    c = nf["Close"]
    e50 = c.ewm(span=50, adjust=False, min_periods=50).mean()
    e200 = c.ewm(span=200, adjust=False, min_periods=200).mean()
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = 100 - 100 / (1 + up / dn)
    return pd.DataFrame({"x4": c > e50 * 1.04, "x6": c > e50 * 1.06, "rsi75": rsi > 75,
                         "below200": c < e200, "below50": c < e50,
                         "below50_2": (c < e50) & (c.shift(1) < e50.shift(1)),
                         "below50_3": (c < e50) & (c.shift(1) < e50.shift(1)) & (c.shift(2) < e50.shift(2))})


def sell(rule, o, h, l, c, e20, e30, e, ep, siglow, nsell, losers_only=False):
    """(return %, exit bar) or None while open. nsell: bool array (Nifty sell flag on that close) or None."""
    n = len(c)
    stop = ep * 0.85
    if rule == "siglow_s":
        stop = min(siglow, ep * 0.999)  # stop at the signal low (never above the buy price)
    last = min(n - 1, e + dipzone.RIDE_MAX_HOLD)
    timeout = rule not in ("ema30", "ema20_only")
    for i in range(e, last + 1):
        if i > e and o[i] <= stop:
            return float(o[i]) / ep * 100 - 100 - COST, i
        if l[i] <= stop:
            return stop / ep * 100 - 100 - COST, i
        if i == e:
            continue
        line = e20[i] if rule in ("ema20", "ema20_only") else e30[i]
        out = not np.isnan(line) and c[i] < line
        if timeout and i - e == dipzone.SLOW_DAYS and c[i] < ep * (1 + dipzone.SLOW_MIN_PCT / 100):
            out = True
        if rule == "siglow_c" and c[i] < siglow:
            out = True
        if nsell is not None and nsell[i] and (not losers_only or c[i] < ep):
            out = True
        if out:
            if i + 1 >= n:
                return None
            return float(o[i + 1]) / ep * 100 - 100 - COST, i + 1
    if last == e + dipzone.RIDE_MAX_HOLD:
        return float(c[last]) / ep * 100 - 100 - COST, last
    return None


def trades(hits, prices, flags):
    rows, cache = [], {}
    for _, hh in hits.iterrows():
        df = prices.get(hh["symbol"])
        sc = hh["scanner_name"]
        sig = bs.signal_bar(df, hh["hit_date"], bs.is_weekly(sc)) if df is not None else None
        if sig is None:
            continue
        sp = sig["end_pos"]
        if not dipzone.passes_filter(sc, dipzone.dist_52w_high(df, sp), dipzone.atr_pct(df, sp)):
            continue
        en = rl.entry("open", *(df[k].to_numpy(dtype=float) for k in ("Open", "High", "Close")), sp, sig["trigger"], 1)
        if en is None:
            continue
        e, ep = en
        if hh["symbol"] not in cache:
            cl = df["Close"]
            f = flags.reindex(df.index).ffill().fillna(False).astype(bool)
            cache[hh["symbol"]] = (*(df[k].to_numpy(dtype=float) for k in ("Open", "High", "Low", "Close")),
                                   cl.ewm(span=20, adjust=False, min_periods=20).mean().to_numpy(),
                                   dipzone.exit_line(cl), {k: f[k].to_numpy() for k in f.columns})
        o, h, l, c, e20, e30, fl = cache[hh["symbol"]]
        siglow = float(df["Low"].iloc[sig["start_pos"]:sp + 1].min())
        for r in RULES:
            if r == "nx_skip4" and fl["x4"][sp]:
                continue
            if r == "n200_skip" and fl["below200"][sp]:
                continue
            if r in ("n50_skip", "n50_skip_los") and fl["below50"][sp]:
                continue
            ns = {"nx_sell4": fl["x4"], "nx_sell6": fl["x6"], "nrsi_sell": fl["rsi75"], "n50_sell": fl["below50"],
                  "n50_sell2": fl["below50_2"], "n50_sell3": fl["below50_3"], "n50_losers": fl["below50"],
                  "n50_skip_los": fl["below50"]}.get(r)
            base = r if r in ("ema30", "siglow_c", "siglow_s", "ema20", "ema20_only") else "current"
            x = sell(base, o, h, l, c, e20, e30, e, ep, siglow, ns, losers_only=r in ("n50_losers", "n50_skip_los"))
            if x is None:
                continue
            rows.append({"rule": r, "scanner": sc, "symbol": hh["symbol"], "cap": hh["marketcap"],
                         "signal": df.index[sp], "entry_date": df.index[e], "exit_date": df.index[x[1]],
                         "ret": x[0], "days": x[1] - e + 1})
    return pd.DataFrame(rows)


def main() -> int:
    from hits import load_hits
    from market_data import NIFTY_TICKER, fetch_daily
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "backtest"
    hits = load_hits(d)
    hits = hits[hits["source"] == "backtest"]
    start = (hits["hit_date"].min() - timedelta(days=dipzone.HISTORY_DAYS)).date().isoformat()
    print(f"{len(hits)} hits, fetching prices since {start}…", flush=True)
    prices = fetch_daily(sorted(hits["symbol"].unique()) + [NIFTY_TICKER], start)
    nf = prices.pop(NIFTY_TICKER, None)
    if nf is None:
        print("Could not fetch Nifty 50 (^NSEI) from Yahoo.")
        return 1
    flags = nifty_flags(nf)
    print(f"Nifty days >4% above its 50-day EMA: {flags['x4'].mean() * 100:.0f}%, >6%: {flags['x6'].mean() * 100:.0f}%, "
          f"RSI>75: {flags['rsi75'].mean() * 100:.0f}%, below the 200-day EMA: {flags['below200'].mean() * 100:.0f}%", flush=True)
    t = trades(hits, prices, flags)
    first = t.groupby("scanner")["entry_date"].min().max()
    t = t[t["entry_date"] >= first]
    res = []
    for r in RULES:
        g = t[t["rule"] == r]
        if g.empty:
            continue
        eq = dipzone.portfolio(g)["equity"]
        lv = g[g["signal"] >= LIVE_FROM]
        res.append({"rule": r, "trades": len(g), "win": (g["ret"] > 0).mean() * 100, "avg": g["ret"].mean(),
                    "days": g["days"].mean(), "cagr": rl._cagr(eq, "2000-01-01", "2100-01-01"),
                    "h1": rl._cagr(eq, *HALVES[0]), "h2": rl._cagr(eq, *HALVES[1]),
                    "y25": rl._cagr(eq, "2025-01-01", "2100-01-01"), "dd": (eq / eq.cummax() - 1).min() * 100,
                    "lv_n": len(lv), "lv_win": (lv["ret"] > 0).mean() * 100 if len(lv) else np.nan,
                    "lv_avg": lv["ret"].mean() if len(lv) else np.nan})
    res = pd.DataFrame(res)
    cur = res[res["rule"] == "current"].iloc[0]
    res["better"] = (res["h1"] > cur["h1"]) & (res["h2"] > cur["h2"]) & (res["dd"] >= cur["dd"] - 1)
    res = res.sort_values("cagr", ascending=False)
    L = [f"# Sell rules and Nifty trend: {d.name}", "",
         f"{len(hits):,} hits, bought at the next open, ₹10L, 15 slots shared, 0.25% costs, from {first:%d %b %Y}. "
         "'Live' = closed trades from signals since 25 Sep 2026 (each trade on its own, not the portfolio).", "",
         "| Rule | Trades | Won | Avg | Days | Per year | 2019-22 | 2023-26 | 2025-26 | Worst fall | Live trades | Live won | Live avg | Better? |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in res.iterrows():
        mark = "**bot rule**" if r["rule"] == "current" else ("✓" if r["better"] else "")
        L.append(f"| {r['rule']} | {r['trades']} | {r['win']:.0f}% | {r['avg']:+.2f}% | {r['days']:.0f} | {r['cagr']:.1f}% | "
                 f"{r['h1']:.1f}% | {r['h2']:.1f}% | {r['y25']:.1f}% | {r['dd']:.1f}% | {r['lv_n']} | {r['lv_win']:.0f}% | "
                 f"{r['lv_avg']:+.2f}% | {mark} |")
    ok = res[res["better"]]
    L += ["", "Better than the bot rule in both halves: " + (", ".join(ok["rule"]) if len(ok) else "none")]
    text = "\n".join(L) + "\n"
    out = ROOT / "reports" / f"nifty_lab_{d.name}.md"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"Saved {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
