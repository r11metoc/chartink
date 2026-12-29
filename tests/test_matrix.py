import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import matrix  # noqa: E402
import screener_company as sc  # noqa: E402

PAGE = (Path(__file__).parent / "fixtures" / "screener_company_demo.html").read_text()
Q = ["Jun 2025", "Sep 2025", "Dec 2025", "Mar 2026", "Jun 2026", "Sep 2026"]


def stock(profit=(10, 10, 10, 10, 14, 15), sales=(100, 100, 100, 100, 120, 125), **over):
    s = {"q": {"sales": dict(zip(Q, sales)), "profit": dict(zip(Q, profit)),
               "op": dict(zip(Q, (15, 15, 15, 15, 20, 21))), "pbt": dict(zip(Q, (13, 13, 13, 13, 18, 20))),
               "other": dict(zip(Q, (1,) * 6))},
         "y": {"profit": {"Mar 2025": 35, "Mar 2026": 40}, "cfo": {"Mar 2024": 20, "Mar 2025": 30, "Mar 2026": 45},
               "inventory_days": {"Mar 2025": 90, "Mar 2026": 80}},
         "sh": {"promoter": {"Sep 2025": 60.0, "Sep 2026": 60.0}}, "de": 0.2, "lender": False, "loss": False}
    s.update(over)
    return s


def test_all_checks_pass():
    r = matrix.evaluate(stock(), pe=20, median=20)
    assert set(r["checks"].values()) == {"pass"} and r["score"] == 100
    assert r["verdict"] == "Study further" and r["stage"] == "Growth confirmed" and not r["flags"]
    assert sum(matrix.WEIGHTS.values()) == 100 and set(matrix.ORDER) == set(matrix.WEIGHTS)


def test_alerts_override_the_score():
    r = matrix.evaluate(stock(), pe=44, median=20)
    assert (r["verdict"], r["alerts"], r["checks"]["valuation"]) == ("Stretched", ["stretch"], "fail")
    r = matrix.evaluate(stock(profit=(10, 10, 10, 10, 9, 8)), pe=20, median=20)
    assert r["verdict"] == "Avoid" and r["alerts"] == ["exit"]


def test_one_good_quarter_is_not_a_turnaround():
    r = matrix.evaluate(stock(profit=(10, 10, 10, 10, 9, 19)), pe=10, median=20)
    assert r["checks"]["profit"] == "part" and r["stage"] == "First better quarter" and r["verdict"] == "Wait"
    assert "only one better quarter so far" in r["flags"]


def test_early_stages():
    down = (10, 10, 10, 10, 9, 8)
    assert matrix.evaluate(stock(profit=down))["stage"] == "Sales up, profit not yet"
    assert matrix.evaluate(stock(profit=down, sales=(100, 100, 100, 100, 90, 90)))["stage"] == "Only cash improving"


def test_smaller_loss_is_not_growth():
    r = matrix.evaluate(stock(profit=(-10, -10, -10, -10, -5, -4), loss=True))
    assert r["checks"]["profit"] == "part" and r["checks"]["valuation"] == "fail" and r["verdict"] == "Wait"


def test_first_profit_after_losses_is_one_good_quarter():
    r = matrix.evaluate(stock(profit=(-20, -20, -20, -20, -5, 4)), pe=None, median=None)
    assert r["checks"]["profit"] == "part" and r["stage"] == "First better quarter" and r["verdict"] == "Wait"
    assert "only one better quarter so far" in r["flags"]


def test_quarters_match_the_same_quarter_a_year_ago():
    s = stock()
    del s["q"]["sales"]["Sep 2025"]  # a gap must not shift the comparison
    assert matrix.evaluate(s)["checks"]["sales"] is not None and matrix.evaluate(s)["verdict"] == "Not enough data"


def test_missing_and_lender():
    r = matrix.evaluate(None)
    assert r["verdict"] == "Not enough data" and r["score"] is None
    r = matrix.evaluate(stock(lender=True, de=6), pe=20, median=20)
    assert r["score"] == 100 and r["checks"]["debt"] == r["checks"]["cash"] == "na"


def test_rank_order():
    row = lambda s, v, sc_, rs=None: {"symbol": s, "verdict": v, "score": sc_, "rs": rs}  # noqa: E731
    out = matrix.rank([row("A", "Avoid", 90), row("N", "Not enough data", None), row("S", "Stretched", 85),
                       row("L", "Study further", 80, 40), row("H", "Study further", 80, 90), row("W", "Wait", 70)])
    assert [(r["symbol"], r["rank"]) for r in out] == [("H", 1), ("L", 2), ("W", 3), ("S", 4), ("A", 5), ("N", None)]


def test_pe_helpers():
    eps = {f"Mar {y}": 10 for y in range(2020, 2027)}
    closes = {f"Mar {y}": 100 + 10 * (y - 2020) for y in range(2020, 2027)}
    assert matrix.pe_median(eps, closes) == (14.0, 5)  # the last five: 12..16
    assert matrix.pe_median({"Mar 2025": -1, "Mar 2026": 10}, closes) == (None, 1)
    assert matrix.pe_now(20, 100, 110) == 22 and matrix.pe_now(20, 1200, 100) == 20  # 1:12 split


def test_parse_series_from_page():
    s = sc.parse_series(PAGE)
    assert s["q"]["profit"]["Sep 2026"] == 25 and s["q"]["profit"]["Sep 2025"] == 10
    assert s["y"]["cfo"] == {"Mar 2025": 35, "Mar 2026": 48} and "TTM" not in s["y"]["profit"]
    assert s["sh"]["promoter"]["Sep 2026"] == 60.9 and s["de"] == 0.30 and not s["lender"] and not s["loss"]


def _cache(tmp_path, monkeypatch, data):
    monkeypatch.setattr(sc, "CACHE", tmp_path / "c.json")
    monkeypatch.setattr(sc, "_mem", None)
    sc.CACHE.write_text(json.dumps(data))


def test_old_cache_is_upgraded_a_few_at_a_time(tmp_path, monkeypatch):
    now = datetime.now(timezone.utc).isoformat()
    _cache(tmp_path, monkeypatch, {f"S{i}": {"fetched_at": now, "data": {"Company ID": "1"}} for i in range(25)})

    class Resp:
        status_code, text = 200, PAGE.replace("<body>", '<body><a href="/announcements/recent/12/">x</a>')

        def raise_for_status(self):
            pass
    go = lambda: sc.refresh([f"S{i}" for i in range(25)], get=lambda u: Resp(), sleep=lambda s: None)  # noqa: E731
    assert [go(), go(), go()] == [sc.MAX_UPGRADES, 5, 0]


def test_page_is_reread_after_results():
    now = datetime(2026, 11, 20, tzinfo=timezone.utc)
    e = {"fetched_at": (now - timedelta(days=10)).isoformat(), "data": {"Company ID": "1"},
         "events": [{"date": "2026-11-12", "what": "results"}]}
    assert sc._stale(e, now, 30) and not sc._stale({**e, "events": []}, now, 30)
    assert not sc._stale({**e, "events": [{"date": "2026-11-19", "what": "results"}]}, now, 30)  # too soon


def test_pe_history_waits_when_a_split_is_half_applied(tmp_path, monkeypatch):
    now = datetime.now(timezone.utc)
    eps = {"Mar 2024": 10, "Mar 2025": 10, "Mar 2026": 10}
    e = {"fetched_at": now.isoformat(), "data": {"Current Price": 200}, "series": {"y": {"eps": eps}}}
    days = pd.date_range("2024-01-01", now.date())
    _cache(tmp_path, monkeypatch, {"OK": e, "SPLIT": e})
    bars = {"OK": pd.DataFrame({"Close": 200.0}, index=days), "SPLIT": pd.DataFrame({"Close": 20.0}, index=days)}
    assert sc.add_pe_history(["OK", "SPLIT"], fetch_daily=lambda s, start: bars) == 1
    assert sc.entry("OK")["pe_hist"]["median"] == 20 and "pe_hist" not in sc.entry("SPLIT")
    assert sc.add_pe_history(["OK"], fetch_daily=lambda s, start: bars) == 0  # same yearly EPS: not fetched again


def test_public_view_has_no_figures(tmp_path, monkeypatch):
    import sqlite3
    now = datetime.now(timezone.utc).isoformat()
    _cache(tmp_path, monkeypatch, {"GOOD": {"fetched_at": now, "series": stock(), "pe_hist": {"median": 20},
                                            "data": {"Price to Earning": 23.4567, "Current Price": 777}}})
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE daily_prices (symbol, date, open, high, low, close, volume)")
    v = matrix.view(conn, ["GOOD", "NEW"], {"GOOD": 80}, today=date(2026, 12, 29))
    assert [r["symbol"] for r in v["rows"]] == ["GOOD", "NEW"] and v["ranked"] == 1
    assert set(v["rows"][0]) == {"symbol", "rs", "asof", "verdict", "stage", "score", "alerts", "flags", "lender",
                                 "quarter", "checks", "rank"}
    assert "23.4" not in json.dumps(v) and "777" not in json.dumps(v)
    old = matrix.view(conn, ["GOOD"], today=date(2028, 1, 1))["rows"][0]
    assert old["verdict"] == "Not enough data"  # never rated on old quarters


def _page(_, year=None, no_cash=False):
    p = PAGE
    if year:
        for y in (2026, 2025, 2024):
            p = p.replace(f" {y} ", f" {y - year} ")
    return p.replace("Cash from Operating Activity", "x") if no_cash else p


def test_standalone_page_replaces_an_outdated_or_incomplete_one(monkeypatch):
    monkeypatch.setattr(sc, "_current", lambda s, today=None: matrix.is_current(s["q"], date(2026, 12, 29)))

    class Resp:
        def __init__(self, text, code=200):
            self.text, self.status_code = text, code

        def raise_for_status(self):
            pass

    def fetch(cons, alone):
        urls = []
        row = sc.fetch("X", get=lambda u: urls.append(u) or (cons if "consolidated" in u else alone), sleep=lambda s: None)
        return row, len(urls)
    good = Resp(PAGE)
    for bad in (_page(None, year=4), _page(None, no_cash=True)):
        row, n = fetch(Resp(bad), good)
        assert n == 2 and "Sep 2026" in row["_series"]["q"]["sales"] and row["_series"]["y"]["cfo"] and row["_series"]["both"]
    assert fetch(good, good)[1] == 1  # a complete consolidated page is enough
    row, n = fetch(Resp(_page(None, year=4)), Resp("", 404))
    assert n == 2 and row is not None  # keeps what there is, and isn't re-read every scan
    assert fetch(Resp("", 404), good) == (None, 1)
