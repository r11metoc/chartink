import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import streak  # noqa: E402


def _pool(rets, start="2026-11-01"):
    days = pd.bdate_range(start, periods=len(rets))
    return pd.DataFrame({"hit_date": days - pd.Timedelta(days=20), "exit_date": days, "ret": rets})


def test_reading_counts_last_window_only():
    p = _pool([5.0] * 30 + [-2.0] * 20)          # last 20 all lost
    r = streak.reading(p, p.exit_date.iloc[-1])
    assert (r["won"], r["n"], r["cold"]) == (0, 20, True)
    r2 = streak.reading(p, p.exit_date.iloc[29])  # only exits up to that day count
    assert (r2["won"], r2["cold"]) == (20, False)


def test_too_few_trades_means_no_gate():
    p = _pool([-1.0] * 5)
    assert streak.reading(p, p.exit_date.iloc[-1]) is None
    assert streak.gate_reason(None, "2027-01-04") is None


def test_gate_starts_on_gate_from_and_uses_threshold():
    cold = {"won": 6, "n": 20, "rate": 0.30, "avg": -1.0, "cold": True}
    assert streak.gate_reason(cold, "2026-12-08") is None            # before GATE_FROM
    assert "running cold" in streak.gate_reason(cold, "2026-12-09")
    warm = {"won": 7, "n": 20, "rate": 0.35, "avg": 1.0, "cold": False}
    assert streak.gate_reason(warm, "2026-12-09") is None


def test_combined_uses_backtest_before_live_start(tmp_path, monkeypatch):
    f = tmp_path / "s.csv"
    pd.DataFrame({"hit_date": ["2026-09-01", "2026-10-01"], "exit_date": ["2026-09-20", "2026-10-20"],
                  "ret": [1.0, 2.0]}).to_csv(f, index=False)
    monkeypatch.setattr(streak, "POOL", f)
    states = [{"date": "2026-10-02", "status": "average", "exit_date": "2026-10-25", "ret": -3.0},
              {"date": "2026-10-03", "status": "holding", "ret": 4.0}]
    p = streak.combined(states, "2026-09-25")
    assert sorted(p["ret"].tolist()) == [-3.0, 1.0]        # backtest after live start dropped, holding not closed


def test_cold_gate_skips_buys_but_keeps_counting(monkeypatch):
    import dipzone
    pool = _pool([-2.0] * 25, start="2026-11-02")
    monkeypatch.setattr(streak, "combined", lambda states, live_from: pool)
    states = [{"scanner": "Dip_Watch", "symbol": "AAA", "date": "2026-12-10", "status": "holding",
               "entry_date": pd.Timestamp("2026-12-11"), "entry": 100.0, "ret": 2.0},
              {"scanner": "Dip_Watch", "symbol": "BBB", "date": "2026-12-01", "status": "holding",
               "entry_date": pd.Timestamp("2026-12-02"), "entry": 100.0, "ret": 2.0}]
    out = dipzone.cold_gate(states)
    assert out[0]["status"] == "skipped" and "running cold" in out[0]["why"] and "entry_date" not in out[0]
    assert out[1]["status"] == "holding"            # before GATE_FROM: unchanged
