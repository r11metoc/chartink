"""Offline tests for the live rule (scripts/dipzone.py)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import dipzone as dz  # noqa: E402


def frame(rows):
    idx = pd.bdate_range("2026-01-05", periods=len(rows))
    return pd.DataFrame(rows, columns=["Open", "High", "Low", "Close"], index=idx)


BUY = (100, 101, 98, 100.5)  # first bar after the signal: bought at its open, 100


def _bo(rows, scanner="63_30_daily", ma=50.0):
    return dz.simulate_breakout(frame(rows), 100.0, scanner, np.full(len(rows), float(ma)))


def test_fifteen_percent_stop():
    s = _bo([BUY, (100, 101, 99, 100), (99, 99.5, 84, 85)], "Bullish_Scanner")   # stop 85
    assert s["status"] == "stop" and abs(s["exit"] - 85) < 1e-9


def test_alerts_only_once():
    import sqlite3
    from datetime import datetime
    conn = sqlite3.connect(":memory:")
    now = datetime(2026, 1, 9, 10, 0)
    s = {"scanner": "63_30_daily", "symbol": "AAA", "date": "2026-01-08", "status": "waiting for breakout",
         "trigger": 100.0, "ml": 80}
    first = dz.new_events(conn, [s], now)
    assert [k for _, _, k in first] == ["setup"] and "Buy above the signal-day high" in dz.format_alerts(first)
    assert "ML 80" in dz.format_alerts(first)
    assert dz.new_events(conn, [s], now) == []


def test_52_week_high_filter():
    idx = pd.bdate_range("2025-01-01", periods=260)
    high = [200.0] + [110.0] * 259                 # old peak at 200, then a range near 100-110
    df = pd.DataFrame({"Open": 100.0, "High": high, "Low": 95.0, "Close": 100.0}, index=idx)
    dist = dz.dist_52w_high(df, 259)               # peak 259 sessions back: just outside 252
    assert dist == round((100 / 110 - 1) * 100, 2)
    assert dz.passes_filter("63_30_daily", dist)               # 9% off -> kept
    assert dz.passes_filter("63_30_daily", dz.dist_52w_high(df, 200))   # near-high filter dropped 27 Nov 2026
    assert dz.passes_filter("Bullish_Scanner", -50.0)          # no filter on other scanners
    assert dz.passes_filter("63_30_daily", None)               # not enough history: keep
    assert dz.dist_52w_high(df, 50) is None


def test_summary_ignores_duplicates():
    states = [{"scanner": "A", "symbol": "X", "status": "holding", "ret": 1.0},
              {"scanner": "A", "symbol": "X", "status": "duplicate"}]
    row = dz.summary(states)["rows"][0]
    assert row["signals"] == 1 and row["holding"] == 1


def test_same_stop_for_all_and_weekly_volatility_filter():
    assert dz.stop_for("Wkly_upswing") == dz.stop_for("63_30_daily") == 15.0
    assert not dz.passes_filter("Wkly_upswing", -2.0, 5.5) and dz.passes_filter("Wkly_upswing", -2.0, 3.0)
    assert dz.passes_filter("Bullish_Scanner", None, 9.0)
    assert dz.passes_filter("63_30_daily", -12.0, 1.0)        # no near-high filter since 27 Nov 2026
    rows = [BUY, (100, 100, 86, 87)]   # bought 100; 12% would stop, 15% (85) not
    assert _bo(rows, "Wkly_upswing")["status"] == "holding"


def _ma(rows, level):
    import numpy as np
    return np.full(len(rows), float(level))


def test_live_rule_rides_until_close_below_average():
    rows = [BUY, (101, 112, 100.5, 111), (111, 120, 110, 119),   # no target: keeps riding
            (119, 119, 108, 109), (108, 109, 107, 108)]          # closes below 110 -> sell next open (108)
    s = _bo(rows, ma=110)
    assert s["status"] == "average" and s["exit"] == 108 and s["target"] is None


def test_close_below_ema_puts_a_stop_at_that_days_low():
    rows = [BUY, (101, 112, 100.5, 111), (111, 111, 108, 109)]   # today's close is below 110: stop at 108
    s = _bo(rows, ma=110)
    assert s["status"] == "holding" and s["trail_stop"] == 108


def test_stop_at_low_is_hit_next_day():
    rows = [BUY, (101, 112, 100.5, 111), (111, 111, 108, 109), (108.5, 109, 107, 107.5)]
    s = _bo(rows, ma=110)
    assert s["status"] == "average" and s["exit"] == 108


def test_stop_at_low_is_cancelled_by_a_close_back_above():
    import numpy as np
    rows = [BUY, (101, 112, 100.5, 111), (111, 111, 108, 109), (109, 113, 108.5, 112), (112, 112, 107, 111)]
    ma = np.array([90, 110, 110, 110, 105.0])   # day 3 closes back above: the 108 stop is cancelled
    s = dz.simulate_breakout(frame(rows), 100.0, "Bullish_Scanner", ma)
    assert s["status"] == "holding" and "trail_stop" not in s


def test_buys_only_above_the_signal_high_within_two_sessions():
    import numpy as np
    s = dz.simulate_breakout(frame([(99, 100.5, 98, 100), (100, 103, 99, 102)]), 101.0, "Bullish_Scanner", np.full(2, 90.0))
    assert s["entry"] == 101.0 and s["entry_date"] == frame([BUY, BUY]).index[1] and not s["gap"]
    g = dz.simulate_breakout(frame([(103, 104, 102, 103.5)]), 101.0, "Bullish_Scanner", np.full(1, 90.0))
    assert g["entry"] == 103 and g["gap"]                                  # gapped above: filled at the open
    n = dz.simulate_breakout(frame([(99, 100, 98, 99), (99, 100.5, 98, 99)]), 101.0, "Bullish_Scanner", np.full(2, 90.0))
    assert n["status"] == "no breakout"                                    # never above 101 in 2 sessions
    w = dz.simulate_breakout(frame([(99, 100, 98, 99)]), 101.0, "Bullish_Scanner", np.full(1, 90.0))
    assert w["status"] == "waiting for breakout" and w["sessions_left"] == 1


def test_apply_slots_limits_and_prefers_midcaps():
    def st(sym, cap, day, entry, status="holding", exit_=None):
        s = {"scanner": "Bullish_Scanner", "symbol": sym, "date": day, "status": status,
             "priority": dz.priority(cap), "entry_date": pd.Timestamp(entry), "entry": 100.0, "ret": 1.0}
        if exit_:
            s["exit_date"] = pd.Timestamp(exit_)
        return s
    states = [st("A", "Smallcap", "2026-11-01", "2026-11-02"),
              st("B", "Midcap", "2026-11-01", "2026-11-02", "stop", "2026-11-03"),
              st("C", "Largecap", "2026-11-03", "2026-11-04", "stop", "2026-11-05"),
              st("D", "Smallcap", "2026-11-05", "2026-11-06")]
    out = dz.apply_slots(states, slots=1)
    s = {x["symbol"]: x["status"] for x in out}
    # 1 slot: the mid cap beats the small cap on 2 Nov; each sale frees the slot for the next buy
    assert s == {"A": "no slot", "B": "stop", "C": "stop", "D": "holding"}


def test_apply_slots_one_position_per_stock():
    a = {"scanner": "Bullish_Scanner", "symbol": "X", "date": "2026-11-01", "status": "holding", "priority": 0,
         "entry_date": pd.Timestamp("2026-11-02"), "entry": 1.0}
    b = {**a, "scanner": "63_30_daily", "entry_date": pd.Timestamp("2026-11-03")}
    assert [x["status"] for x in dz.apply_slots([a, b], slots=15)] == ["holding", "no slot"]


def test_exit_line_is_20_day_ema():
    import numpy as np
    c = pd.Series(np.arange(1, 61, dtype=float))
    line = dz.exit_line(c)
    assert np.isnan(line[18]) and not np.isnan(line[19])
    assert abs(line[-1] - c.ewm(span=20, adjust=False).mean().iloc[-1]) < 1e-9


def test_no_slot_stock_can_be_bought_on_a_later_signal():
    def st(sym, day, entry, status="holding", exit_=None):
        s = {"scanner": "Bullish_Scanner", "symbol": sym, "date": day, "status": status, "priority": 1,
             "entry_date": pd.Timestamp(entry), "entry": 100.0, "ret": 1.0}
        if exit_:
            s["exit_date"] = pd.Timestamp(exit_)
        return s
    a = st("A", "2026-11-01", "2026-11-02", "stop", "2026-11-05")   # holds the only slot until 5 Nov
    b1 = st("B", "2026-11-02", "2026-11-03")                        # no slot
    b2 = st("B", "2026-11-05", "2026-11-06")                        # later signal: slot free again
    out = dz.apply_slots([a, b1, b2], slots=1)
    assert [x["status"] for x in out] == ["stop", "no slot", "holding"]


def test_time_out_sells_slow_trade_after_15_sessions():
    import numpy as np
    rows = [(100, 101, 99, 100)] + [(100, 101.5, 99.5, 101)] * 15 + [(100.5, 101, 100, 100.5)] * 2
    s = dz.simulate_breakout(frame(rows), 100.0, "Bullish_Scanner", np.full(len(rows), 90.0))
    assert s["status"] == "slow" and s["exit"] == 100.5 and s["exit_date"] == frame(rows).index[16]


def test_time_out_keeps_trade_up_3pct():
    import numpy as np
    rows = [(100, 101, 99, 100)] + [(104, 105, 103.5, 104)] * 20
    s = dz.simulate_breakout(frame(rows), 100.0, "Bullish_Scanner", np.full(len(rows), 90.0))
    assert s["status"] == "holding"


def test_nifty_flags_need_three_closes_below_ema():
    idx = pd.bdate_range("2025-01-01", periods=80)
    close = [100.0 + i for i in range(75)] + [50.0, 50.0, 50.0, 200.0, 200.0]
    f = dz.nifty_sell_flags(pd.DataFrame({"Close": close}, index=idx))
    assert not f.iloc[75] and not f.iloc[76] and f.iloc[77] and not f.iloc[78]


def test_shadow_nifty_rule_sells_at_next_open():
    import numpy as np
    rows = [(100, 101, 99, 100)] + [(105, 106, 104, 105)] * 10
    ns = np.zeros(len(rows), bool)
    ns[4] = True
    s = dz.simulate_breakout(frame(rows), 100.0, "Bullish_Scanner", np.full(len(rows), 90.0), ns)
    assert s["status"] == "nifty" and s["exit"] == 105 and s["exit_date"] == frame(rows).index[5]
    plain = dz.simulate_breakout(frame(rows), 100.0, "Bullish_Scanner", np.full(len(rows), 90.0))
    assert plain["status"] == "holding"


def test_nifty_check_compares_books():
    states = [{"symbol": "A", "scanner": "Bullish_Scanner", "entry_date": pd.Timestamp("2026-10-01"),
               "status": "holding", "ret": 10.0, "shadow": {"status": "nifty", "ret": 4.0, "exit_date": pd.Timestamp("2026-10-20")}},
              {"symbol": "B", "scanner": "63_30_daily", "entry_date": pd.Timestamp("2026-10-02"),
               "status": "average", "ret": -5.0, "shadow": {"status": "average", "ret": -5.0}}]
    c = dz.nifty_check(states)
    assert c["bot"] == {"closed": 1, "won": 0, "booked": -5000, "open": 10000}
    assert c["nifty"] == {"closed": 2, "won": 1, "booked": -1000, "open": 0}
    assert [d["symbol"] for d in c["differs"]] == ["A"]


def test_watchlist_breakout_needs_close_above_band_and_3pct_within_3_sessions():
    idx = pd.bdate_range("2026-01-01", periods=30)
    close = [100.0 + (0.2 if i % 2 else -0.2) for i in range(30)]   # flat: a tight band
    close[24] = 104.0                                                 # +3.8% close above the band
    df = pd.DataFrame({"Open": close, "High": close, "Low": close, "Close": close}, index=idx)
    # seen 2 sessions before the breakout: buy signal on the breakout day
    assert dz.watch_breakout_days(df, [idx[22]]) == [idx[24]]
    # seen 4 sessions before: too late, no signal
    assert dz.watch_breakout_days(df, [idx[20]]) == []
    # the watchlist day itself never counts
    assert dz.watch_breakout_days(df, [idx[24]]) == []
    # a smaller gain is not a breakout
    small = df.copy()
    small.iloc[24] = 101.5
    assert dz.watch_breakout_days(small, [idx[22]]) == []


def test_watchlist_scanner_is_not_a_buy_scanner():
    assert "6330" in dz.WATCH_ONLY and dz.WATCH_ONLY["6330"] == "6330_BO"
