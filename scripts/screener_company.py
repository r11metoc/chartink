"""Fundamentals of the scanner stocks from their Screener.in company pages.

For each stock the Chartink scanners pick, the bot reads its public company
page (screener.in/company/<code>/consolidated/, else the standalone page) at
most once every REFRESH_DAYS, a few seconds apart, and maps it to Screener's
own column names (the ones main_screen.py and valuepick_score.py use).
Pledge isn't on the public page, so that check stays "not checked".

Screener's terms allow personal viewing only and forbid copying or public
display, so the figures are kept out of the public repo: they live in
data/screener_cache.json, which is git-ignored and carried between runs in
GitHub's private Actions cache. The public website shows only pass/fail and
which conditions fail; Telegram (private) gets the figures.

fundamentals.py uses this first and falls back to Yahoo when a page can't be
read.
"""

from __future__ import annotations

import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "screener_cache.json"
REFRESH_DAYS = 30
DELAY_S = 3
MAX_UPGRADES = 20  # older cache entries re-read per run, so a scan stays inside its time limit
MAX_FAILS = 5  # stop for this run after this many failed pages in a row (blocked or down)
UA = "Mozilla/5.0 (compatible; personal-scanner-bot)"


def _num(text) -> float | None:
    if text is None:
        return None
    t = re.sub(r"[₹,%\s]|Cr\.?", "", str(text))
    try:
        return float(t)
    except ValueError:
        return None


def _table(soup, section_id: str, which: int = 0) -> tuple[list[str], dict[str, list]]:
    """(column headers, {row label: [values]}) of a statement table."""
    sec = soup.find("section", id=section_id)
    tables = sec.find_all("table", class_="data-table") if sec else []
    if len(tables) <= which:
        return [], {}
    t = tables[which]
    heads = [th.get_text(" ", strip=True) for th in t.select("thead th")][1:]
    rows = {}
    for tr in t.select("tbody tr"):
        cells = tr.find_all("td")
        if not cells:
            continue
        label = re.sub(r"\s*\+\s*$", "", cells[0].get_text(" ", strip=True).replace("\xa0", " ")).strip()
        rows[label] = [_num(c.get_text(strip=True)) for c in cells[1:]]
    return heads, rows


def _growth(new, old):
    return round((new / old - 1) * 100, 1) if new is not None and old and old > 0 else None


def parse(page: str) -> dict:
    """Screener-column row from one company page ('' = not available)."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(page, "html.parser")
    top = {}
    for li in soup.select("#top-ratios li"):
        name = li.find(class_="name")
        nums = li.select(".number")
        if name and nums:
            top[name.get_text(strip=True)] = [_num(n.get_text()) for n in nums]
    first = lambda k: (top.get(k) or [None])[0]  # noqa: E731

    _, q = _table(soup, "quarters")
    pl_heads, pl = _table(soup, "profit-loss")
    _, bs = _table(soup, "balance-sheet")
    _, cf = _table(soup, "cash-flow")
    _, ra = _table(soup, "ratios")
    _, sh = _table(soup, "shareholding")

    annual = [i for i, h in enumerate(pl_heads) if not h.upper().startswith("TTM")]
    pick = lambda vals, k: vals[annual[k]] if vals and len(annual) >= -k and annual[k] < len(vals) else None  # noqa: E731
    np_ = pl.get("Net Profit") or pl.get("Profit after tax")
    sales = pl.get("Sales") or pl.get("Revenue")
    opm = pl.get("OPM %") or pl.get("Financing Margin %")
    qnp = q.get("Net Profit") or []
    last = lambda vals, k=-1: vals[k] if vals and len(vals) >= -k else None  # noqa: E731

    eq = (last(bs.get("Equity Capital")) or 0) + (last(bs.get("Reserves")) or 0)
    debt = last(bs.get("Borrowings"))
    dd = ra.get("Debtor Days") or []

    def compounded(title):
        for t in soup.select("table.ranges-table"):
            th = t.find("th")
            if th and title in th.get_text():
                for tr in t.find_all("tr"):
                    tds = tr.find_all("td")
                    if len(tds) == 2 and tds[0].get_text(strip=True).startswith("3 Years"):
                        return _num(tds[1].get_text())
        return None

    ind = soup.select('#peers a[title="Industry"]')
    cid = re.search(r"/announcements/recent/(\d+)/", page)
    bse = re.search(r"bseindia\.com/stock-share-price/[^/\"]+/[^/\"]+/(\d{6})/", page)
    out = {
        "Name": (soup.find("h1").get_text(strip=True) if soup.find("h1") else ""),
        "Industry": ind[-1].get_text(strip=True) if ind else "",
        "BSE Code": bse.group(1) if bse else None,
        "Company ID": cid.group(1) if cid else None,
        "Current Price": first("Current Price"),
        "High price": first("High / Low"),
        "Market Capitalization": first("Market Cap"),
        "Price to Earning": first("Stock P/E"),
        "Return on capital employed": first("ROCE") if first("ROCE") is not None else last(ra.get("ROCE %")),
        "Return on equity": first("ROE"),
        "OPM": pick(opm, -1),
        "Debt to equity": round(debt / eq, 2) if debt is not None and eq > 0 else None,
        "Pledged percentage": None,  # not on the public page
        "Promoter holding": last(sh.get("Promoters")),
        "Sales growth 3Years": compounded("Compounded Sales Growth"),
        "Profit growth 3Years": compounded("Compounded Profit Growth"),
        "Sales growth": _growth(pick(sales, -1), pick(sales, -2)),
        "Profit growth": _growth(pick(np_, -1), pick(np_, -2)),
        "YOY Quarterly profit growth": _growth(last(qnp), last(qnp, -5)) if len(qnp) >= 5 else None,
        "Profit after tax": pick(np_, -1),
        "CFO": last(cf.get("Cash from Operating Activity")),
        "Debt": debt,
        "Debt Change": round(debt - last(bs.get("Borrowings"), -2), 1)
        if debt is not None and last(bs.get("Borrowings"), -2) is not None else None,
        "Debtor days": last(dd),
        "Debtor Days Ch": round(dd[-1] - dd[-2], 1) if len(dd) >= 2 and None not in dd[-2:] else None,
    }
    return {k: ("" if v is None else v) for k, v in out.items()}


def parse_series(page: str) -> dict:
    """The quarters and years matrix.py compares, keyed by period ('Sep 2026')."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(page, "html.parser")

    def rows(section: str, names: dict[str, tuple]) -> dict:
        heads, table = _table(soup, section)
        out = {}
        for key, labels in names.items():
            vals = next((table[x] for x in labels if x in table), [])
            got = {h: v for h, v in zip(heads, vals) if v is not None and re.fullmatch(r"[A-Z][a-z]{2} \d{4}", h)}
            if got:
                out[key] = got
        return out

    _, qt = _table(soup, "quarters")
    q = rows("quarters", {"sales": ("Sales", "Revenue"), "profit": ("Net Profit",),
                          "op": ("Operating Profit", "Financing Profit"), "other": ("Other Income",),
                          "pbt": ("Profit before tax",)})
    y = {**rows("profit-loss", {"profit": ("Net Profit", "Profit after tax"), "eps": ("EPS in Rs",)}),
         **rows("cash-flow", {"cfo": ("Cash from Operating Activity",)}),
         **rows("ratios", {"inventory_days": ("Inventory Days",)})}
    ttm = list((q.get("profit") or {}).values())[-4:]
    row = parse(page)
    return {"q": q, "y": y, "sh": rows("shareholding", {"promoter": ("Promoters",)}),
            "de": row["Debt to equity"] if row["Debt to equity"] != "" else None,
            "lender": "Financing Profit" in qt or "Financing Margin %" in qt,
            "loss": len(ttm) == 4 and sum(ttm) <= 0}


EVENTS_V = 2  # bump when parse_events changes, so cached dates are re-read
_MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_DATE = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s*(?:of\s+)?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s*(20\d\d)\b", re.I)
_MDY = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d\d)\b", re.I)
_DMY = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d\d)\b")


def parse_events(fragment: str) -> list[dict]:
    """Board meetings announced in a Screener announcements list:
    [{'date': 'YYYY-MM-DD', 'what': 'results' | 'board meeting'}], newest first."""
    from bs4 import BeautifulSoup
    out = []
    for li in BeautifulSoup(fragment, "html.parser").find_all("li"):
        text = " ".join(li.get_text(" ", strip=True).split())
        if not re.search(r"board\s+meet", text, re.I):
            continue
        dates = [f"{y}-{_MONTHS[m[:3].lower()]:02d}-{int(d):02d}" for d, m, y in _DATE.findall(text)]
        dates += [f"{y}-{_MONTHS[m[:3].lower()]:02d}-{int(d):02d}" for m, d, y in _MDY.findall(text)]
        dates += [f"{y}-{int(mo):02d}-{int(d):02d}" for d, mo, y in _DMY.findall(text) if 1 <= int(mo) <= 12]
        if dates:
            out.append({"date": max(dates), "what": "results" if re.search(r"result", text, re.I) else "board meeting"})
    return out


def events(symbol: str) -> list[dict]:
    cached(symbol)
    e = (_mem or {}).get(symbol) or {}
    return e.get("events", [])


def refresh_events(symbols: list[str], hours: int = 20, get=None, sleep=time.sleep) -> int:
    """Re-read the recent announcements (a small page) of the stocks that
    matter once a day, for board-meeting / results dates."""
    global _mem
    data = _load()
    if get is None:
        import requests
        get = lambda url: requests.get(url, headers={"User-Agent": UA}, timeout=30)  # noqa: E731
    now = datetime.now(timezone.utc)
    n = fails = 0
    for sym in sorted(set(symbols)):
        e = data.get(sym)
        cid = e and e["data"].get("Company ID")
        fresh = e and e.get("events_v") == EVENTS_V and e.get("events_at") and \
            now - datetime.fromisoformat(e["events_at"]) < timedelta(hours=hours)
        if not cid or fresh:
            continue
        try:
            r = get(f"https://www.screener.in/announcements/recent/{cid}/")
            r.raise_for_status()
            fails = 0
        except Exception:
            fails += 1
            if fails >= MAX_FAILS:
                break
            continue
        e["events"], e["events_at"], e["events_v"] = parse_events(r.text), now.isoformat(), EVENTS_V
        n += 1
        sleep(DELAY_S)
    CACHE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    _mem = data
    return n


def _load() -> dict:
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:
        return {}


_mem: dict | None = None


def cached(symbol: str) -> dict | None:
    global _mem
    if _mem is None:
        _mem = _load()
    e = _mem.get(symbol)
    return dict(e["data"], **{"NSE Code": symbol}) if e else None


def entry(symbol: str) -> dict | None:
    """Everything cached for a stock (private: never publish the figures)."""
    cached(symbol)
    return (_mem or {}).get(symbol)


def fetched_at(symbol: str) -> str | None:
    cached(symbol)
    e = (_mem or {}).get(symbol)
    return e["fetched_at"][:10] if e else None


def _current(s: dict | None, today=None) -> bool:
    """Whether a page has recent quarters (some consolidated pages stopped years ago)."""
    import matrix
    return matrix.is_current((s or {}).get("q") or {}, today or datetime.now(timezone.utc).date())


def _complete(s: dict | None) -> bool:
    return _current(s) and bool(((s or {}).get("y") or {}).get("cfo"))


def fetch(symbol: str, get=None, sleep=time.sleep) -> dict | None:
    """Row for one stock: the consolidated page, unless it is out of date or has
    no cash flows and the standalone page is better. None if not found."""
    if get is None:
        import requests
        get = lambda url: requests.get(url, headers={"User-Agent": UA}, timeout=30)  # noqa: E731
    best, best_key = None, None
    for k, path in enumerate(("consolidated/", "")):
        if k:
            sleep(DELAY_S)
        r = get(f"https://www.screener.in/company/{symbol}/{path}")
        if r.status_code == 404:
            break
        r.raise_for_status()
        row = parse(r.text)
        row["_events"] = parse_events(r.text)
        s = row["_series"] = parse_series(r.text)
        if row["Profit after tax"] == "" and row["Market Capitalization"] == "":
            continue
        key = (row["Profit after tax"] != "", _current(s), bool(s["y"].get("cfo")))
        if best is None or key > best_key:  # a tie keeps the consolidated page
            best, best_key = row, key
        if all(key):
            break
    if best:
        best["_series"]["both"] = k == 1  # the standalone page was tried too
    return best


def _stale(e: dict | None, now: datetime, days: int) -> bool:
    if not e or "Company ID" not in e["data"]:
        return True
    at = datetime.fromisoformat(e["fetched_at"])
    if (now - at).days >= days:
        return True
    # New results: re-read two days after the board meeting instead of waiting out the month.
    seen, by = at.date().isoformat(), (now - timedelta(days=2)).date().isoformat()
    return any(x["what"] == "results" and seen <= x["date"] <= by and (now - at).days >= 2 for x in e.get("events") or [])


def add_pe_history(symbols: list[str], fetch_daily=None) -> int:
    """Median P/E of the last five year-ends (matrix.py) for stocks whose yearly
    EPS is new: the page has no old prices, so those come from Yahoo."""
    global _mem
    import matrix
    data = _load()
    todo = {}
    for sym in sorted(set(symbols)):
        e = data.get(sym) or {}
        eps = ((e.get("series") or {}).get("y") or {}).get("eps")
        if eps and (e.get("pe_hist") or {}).get("eps") != eps:
            todo[sym] = eps
    if not todo:
        return 0
    if fetch_daily is None:
        from market_data import fetch_daily
    today = datetime.now(timezone.utc).date()
    bars = fetch_daily(list(todo), (today - timedelta(days=int(5.5 * 365))).isoformat())
    n = 0
    for sym, eps in todo.items():
        df = bars.get(sym)
        if df is None or df.empty:
            continue
        price = data[sym]["data"].get("Current Price") or None
        seen = df["Close"][df.index <= data[sym]["fetched_at"][:10]]
        if not price or seen.empty or not 0.8 <= seen.iloc[-1] / price <= 1.25:
            continue  # one side is adjusted for a split or bonus and the other isn't yet: try again next run
        closes = {}
        for h in eps:
            m = df["Close"][(df.index.year == int(h[-4:])) & (df.index.month == matrix.MONTHS[h[:3]])]
            if len(m):
                closes[h] = float(m.iloc[-1])
        median, years = matrix.pe_median(eps, closes)
        data[sym]["pe_hist"] = {"median": median, "years": years, "eps": eps}
        n += 1
    CACHE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    _mem = data
    return n


def refresh(symbols: list[str], days: int = REFRESH_DAYS, get=None, sleep=time.sleep) -> int:
    global _mem
    data = _load()
    now = datetime.now(timezone.utc)
    done = fails = upgrades = 0
    for sym in sorted(set(symbols)):
        e = data.get(sym)
        if not _stale(e, now, days):
            s = e.get("series")
            if (s and (s.get("both") or _complete(s))) or upgrades >= MAX_UPGRADES:
                continue
            upgrades += 1  # no matrix figures yet, or from an outdated page: re-read a few per run
        try:
            row = fetch(sym, get, sleep)
            fails = 0
        except Exception as ex:
            fails += 1
            print(f"  {sym}: Screener page failed ({ex.__class__.__name__})")
            if fails >= MAX_FAILS:
                print("  Screener isn't answering; the rest wait for the next run (Yahoo covers them).")
                break
            continue
        if row:
            ev, series = row.pop("_events", []), row.pop("_series", {})
            data[sym] = {"fetched_at": now.isoformat(), "data": row, "series": series,
                         "events": ev, "events_at": now.isoformat(),
                         **({"pe_hist": e["pe_hist"]} if e and "pe_hist" in e else {})}
            done += 1
        sleep(DELAY_S)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    _mem = data
    return done
