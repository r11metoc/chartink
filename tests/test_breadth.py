import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import breadth  # noqa: E402


def _frame(closes, vol=100_000):
    idx = pd.bdate_range("2026-01-01", periods=len(closes))
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"Open": c, "High": c, "Low": c, "Close": c, "Volume": float(vol)})


def test_compute_counts_stocks_above_40_day_average():
    up = _frame(np.linspace(100, 200, 60))
    down = _frame(np.linspace(200, 100, 60))
    thin = _frame(np.linspace(100, 200, 60), vol=1_000)   # too little volume: not counted
    b = breadth.compute({"UP": up, "DOWN": down, "THIN": thin})
    assert b["n"].iloc[-1] == 2
    assert b["t40"].iloc[-1] == 50.0
    assert len(b) == 21   # only days with a 40-day average


def test_gate_blocks_weak_market_only_after_start():
    assert breadth.gate_reason(None, "2026-12-08") is None
    assert breadth.gate_reason(55.0, "2026-12-08") is None
    assert "weak market" in breadth.gate_reason(31.0, "2026-12-08")
    assert breadth.gate_reason(31.0, "2026-11-20") is None   # earlier paper trades unchanged


def test_t40_on_uses_recent_reading_only():
    h = pd.DataFrame({"t40": [30.0, 60.0]}, index=pd.to_datetime(["2026-12-01", "2026-12-02"]))
    assert breadth.t40_on(h, "2026-12-02") == 60.0
    assert breadth.t40_on(h, "2026-12-03") == 60.0
    assert breadth.t40_on(h, "2026-12-20") is None


def test_update_writes_completed_days_and_skips_when_current(tmp_path, monkeypatch):
    monkeypatch.setattr(breadth, "SEED", tmp_path / "none.csv")
    conn = sqlite3.connect(":memory:")
    frames = {"A": _frame(np.linspace(100, 200, 60)), "B": _frame(np.linspace(200, 100, 60))}
    last = frames["A"].index[-1]
    calls = []
    def fetch(symbols, start):
        calls.append(1)
        return frames
    now = datetime(last.year, last.month, last.day, 16, 0)
    assert breadth.update(conn, now, fetch) > 0
    assert breadth.update(conn, now, fetch) == 0 and len(calls) == 1
    v = breadth.view(breadth.history(conn))
    assert v["t40"] == 50.0 and v["open"] is True


def test_setup_frame_measures_leg_base_and_tightness():
    import breakout_sim as bs
    up = np.r_[np.full(60, 100.0), np.linspace(100, 200, 100), np.full(40, 200.0)]  # a doubling leg, then a flat base
    df = _frame(up)
    f = bs.setup_frame(df)
    assert abs(f["leg_x"].iloc[-1] - 2.0) < 0.05
    assert abs(f["base30_depth"].iloc[-1] - 1.0) < 1e-9
    assert abs(f["tight5"].iloc[-1] - 1.0) < 1e-9
    assert set(bs.SETUP_COLUMNS) <= set(bs.FEATURE_COLUMNS) and "breadth_t40" in bs.FEATURE_COLUMNS


def test_ranker_ignores_a_model_trained_on_other_features(tmp_path):
    import json
    import ranker
    p = tmp_path / "m.json"
    p.write_text(json.dumps({"on": True, "features": ["old"]}))
    assert ranker.load(p) is None
    p.write_text(json.dumps({"on": True, "features": ranker.FEATURES}))
    assert ranker.load(p)["on"] is True


def _mm_row(d, up4, dn4, r5, r10, b, s, qb, qs):
    return {"Date": d, "4% bull": str(up4), "4% bear": str(dn4), "5-day ratio": str(r5), "10-day ratio": str(r10),
            "Q25 bull": str(qb), "Q25 bear": str(qs), "M25 bull": "10", "M25 bear": "5", "M50 bull": "3",
            "M50 bear": "1", "34/13 bull": str(b), "34/13 bear": str(s), "T2108 %": "51.43"}


def test_monitor_date_parsing():
    assert breadth.parse_monitor_date("7th Dec'26") == "2026-12-07"
    assert breadth.parse_monitor_date("21st Oct'26") == "2026-10-21"
    assert breadth.parse_monitor_date("Date") is None


def test_monitor_store_and_read():
    import sqlite3
    conn = sqlite3.connect(":memory:")
    rows = [_mm_row("23rd Oct'26", 35, 528, 0.19, 0.4, 192, 1342, 178, 525),
            _mm_row("7th Dec'26", 160, 37, 3.13, 2.35, 782, 411, 323, 286),
            {"Date": "bad"}]
    del rows[0]["T2108 %"]                                     # older rows without the column still load
    for k in ("M25 bull", "M25 bear", "M50 bull", "M50 bear"):  # trimmed widget: optional
        del rows[1][k]
    assert breadth.save_monitor(conn, rows) == 2
    assert breadth.save_monitor(conn, rows[1:2]) == 1          # same day again overwrites
    m = breadth.monitor_history(conn)
    assert len(m) == 2
    r = breadth.read_monitor(m)
    assert r["date"] == "2026-12-07" and r["label"] == "Strong" and (r["score"], r["max"]) == (3, 3)
    assert r["t2108"] == 51.43 and any("T2108 51%" in n for n in r["notes"]) and r["action"]
    w = breadth.read_monitor(m.iloc[:1])
    assert w["label"] == "Washout" and w["score"] == 0 and w["max"] == 2   # no T2108 on that row


def test_market_monitor_table_is_kept_not_a_scanner():
    import types, sys as _s
    _s.modules.setdefault("playwright", types.ModuleType("playwright"))
    pw = types.ModuleType("playwright.sync_api"); pw.sync_playwright = None
    _s.modules.setdefault("playwright.sync_api", pw)
    import scrape_dashboard as sd
    tables = [{"headers": ["Symbol", "Price"], "rows": [["AAA", "1"]], "named": "Dip_Watch"},
              {"headers": ["Date", "4% bull", "4% bear"], "rows": [["7th Dec'26", "160", "37"]], "named": None}]
    sd._keep_market_monitor(tables)
    assert sd.MARKET_MONITOR == [{"Date": "7th Dec'26", "4% bull": "160", "4% bear": "37"}]


def _frames(n_days=300, n_stocks=6):
    idx = pd.bdate_range("2025-06-02", periods=n_days)
    out = {}
    for k in range(n_stocks):
        drift = (k - 2) * 0.002                     # stocks 0-1 fall, 3-5 rise
        c = 100 * np.exp(np.cumsum(np.full(n_days, drift)))
        out[f"S{k}"] = pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c,
                                     "Volume": np.full(n_days, 1e6)}, index=idx)
    return out


def test_hilo_counts_new_highs_and_lows():
    hl = breadth.compute_hilo(_frames())
    last = hl.iloc[-1]
    assert last["n"] == 6
    assert last["h52"] == 3 and last["l52"] == 2      # risers at highs, fallers at lows, flat stock neither
    assert last["h1m"] == 3 and last["l1m"] == 2


def test_rs_rating_orders_by_strength():
    rs = breadth.compute_rs(_frames())
    assert rs.idxmax() == "S5" and rs.idxmin() == "S0"
    assert rs.between(1, 99).all()


def test_hilo_view_and_rs_map_from_db():
    conn = sqlite3.connect(":memory:")
    breadth.ensure(conn)
    conn.executemany("INSERT INTO hilo VALUES (?,?,?,?,?,?,?,?)",
                     [("2026-12-07", 100, 30, 10, 12, 5, 8, 2), ("2026-12-08", 100, 10, 30, 4, 9, 1, 6)])
    conn.executemany("INSERT INTO rs VALUES (?,?,?)", [("AAA", 92, "2026-12-08"), ("BBB", 15, "2026-12-08")])
    v = breadth.view_hilo(conn)
    assert v["date"] == "2026-12-08" and v["rows"][2] == {"span": "52 weeks", "highs": 1, "lows": 6}
    assert v["heat"]["score"] == [20.0, -20.0]
    assert breadth.rs_map(conn, ["AAA", "ZZZ"]) == {"AAA": 92}


def test_mbm_lines_and_reading():
    m = breadth.compute_mbm(_frames(n_days=120))
    last = m.iloc[-1]
    assert last["t10"] == 50.0 and last["t50"] == 50.0      # 3 risers of 6 above both averages
    idx = pd.date_range("2026-11-01", periods=8)
    wash = pd.DataFrame({"t10": [30, 25, 20, 15, 12, 10, 9, 8], "t50": [30, 28, 25, 22, 20, 18, 16, 15]}, index=idx)
    assert breadth.read_mbm(wash)["label"] == "Washout"
    up = pd.DataFrame({"t10": [20, 22, 25, 28, 35, 42, 45, 48], "t50": [35, 35, 35, 36, 36, 37, 38, 39]}, index=idx)
    assert breadth.read_mbm(up)["label"] == "Rebound starting"
    hot = pd.DataFrame({"t10": [70, 75, 80, 82, 85, 86, 88, 90], "t50": [60] * 8}, index=idx)
    assert breadth.read_mbm(hot)["label"] == "Overheated"


def test_hi52_distance():
    import pandas as pd
    idx = pd.bdate_range("2025-01-01", periods=260)
    up = pd.DataFrame({"Open": 100.0, "High": [100.0 + i for i in range(260)], "Low": 99.0, "Close": [100.0 + i for i in range(260)], "Volume": 1e6}, index=idx)
    dn = up.copy(); dn["Close"] = list(dn["Close"][:-1]) + [250.0]
    s = breadth.compute_hi52({"UP": up, "DN": dn})
    assert s["UP"] == 0 and round(s["DN"], 1) == round((250 / 359 - 1) * 100, 1)


def test_equal_weight_index():
    import pandas as pd
    idx = pd.bdate_range("2025-01-01", periods=30)
    a = pd.DataFrame({"Open": 100.0, "High": 101.0, "Low": 99.0, "Close": [100.0 * 1.01 ** i for i in range(30)], "Volume": 1e6}, index=idx)
    b = a.copy(); b["Close"] = 100.0
    e = breadth.compute_ewi({"A": a, "B": b})
    assert e.iloc[-1] > e.iloc[0] and round(e.iloc[-1] / e.iloc[-2] - 1, 4) == 0.005  # average of +1% and 0%
