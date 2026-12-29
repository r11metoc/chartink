"""Investment matrix: is the business behind a signal turning, and is that
already in the price? Shown when a stock is tapped, and used to rank the
stocks the scanners picked (More -> Ranking). Information only: it never
changes a buy or sell.

Eight checks, each pass / part / fail / n/a, weighted to a 0-100 score. Quarters
are always compared with the same quarter a year earlier (seasonal businesses).
Two alerts override the score:
  exit     profit below a year ago for two quarters running
  stretch  P/E at least STRETCH times its own median of the last year-ends
and a stage says how far a turnaround has come (cash usually turns first, then
sales, then profit, then the valuation).

The limits were chosen after studying one company (Sheetal Cool, 2022-26) and
have NOT been backtested: there are no point-in-time fundamentals to test on.

Input: the figures screener_company.py keeps in its private cache. view() gives
the public app only the verdict, stage, score, rank and pass/fail marks, never
the figures (Screener allows personal viewing only).
"""

from __future__ import annotations

import statistics
from datetime import date

WEIGHTS = {"profit": 20, "sales": 15, "cash": 15, "valuation": 15, "debt": 10, "stock": 10, "margin": 10, "promoter": 5}
LABELS = {"sales": "Sales growing", "profit": "Profit growing", "margin": "Margin improving",
          "cash": "Cash backs profit", "debt": "Debt is low", "stock": "Inventory not building up",
          "valuation": "Price not ahead of itself", "promoter": "Promoter not selling"}
ORDER = ["cash", "debt", "stock", "sales", "margin", "profit", "valuation", "promoter"]
LENDER_NA = {"cash", "debt", "stock", "margin"}  # deposits and loans are a lender's raw material
CREDIT = {"pass": 1.0, "part": 0.5, "fail": 0.0}
DE_GOOD, DE_MAX = 0.5, 1.0
FAIR, STRETCH = 1.25, 2.0      # P/E as a multiple of its own median
STUDY_MIN = 75                 # score needed for "Study further"
MIN_COVERAGE = 0.7             # share of the applicable weight that must have data
MIN_PE_YEARS = 3
MAX_QUARTER_MONTHS = 8         # older than this = the page is out of date
OTHER_INCOME_MAX = 0.3         # of the quarter's profit before tax
VERDICTS = ["Study further", "Wait", "Stretched", "Avoid", "Not enough data"]  # ranking order
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def _at(rows: dict, name: str, head: str):
    return (rows.get(name) or {}).get(head)


def _year_ago(head: str) -> str:
    return f"{head[:-4]}{int(head[-4:]) - 1}"


def _key(head: str) -> tuple[int, int]:
    return int(head[-4:]), MONTHS[head[:3]]


def _periods(rows: dict, name: str) -> list[str]:
    """Period names ('Sep 2026') that have a figure, oldest first."""
    return sorted((h for h, v in (rows.get(name) or {}).items() if v is not None and h[:3] in MONTHS), key=_key)


def is_current(q: dict, today: date) -> bool:
    """Whether the latest quarter is recent enough to judge the business on."""
    heads = _periods(q, "sales")
    if not heads:
        return False
    y, m = _key(heads[-1])
    return (today.year - y) * 12 + today.month - m <= MAX_QUARTER_MONTHS


def _yoy(q: dict, name: str) -> list[tuple[float, float] | None]:
    """[(now, a year ago) of the latest quarter, the same for the one before]."""
    heads = _periods(q, "sales")[-2:][::-1]
    out = []
    for h in heads:
        new, old = _at(q, name, h), _at(q, name, _year_ago(h))
        out.append((new, old) if new is not None and old is not None else None)
    return (out + [None, None])[:2]


def pe_median(eps: dict, closes: dict) -> tuple[float | None, int]:
    """Median P/E of the last five year-ends: (median, how many had a profit).
    eps and closes: {'Mar 2026': value}."""
    pes = [closes[h] / eps[h] for h in _periods({"eps": eps}, "eps")[-5:] if eps[h] > 0 and closes.get(h)]
    return (round(statistics.median(pes), 1), len(pes)) if len(pes) >= MIN_PE_YEARS else (None, len(pes))


def pe_now(page_pe, page_price, last_close) -> float | None:
    """The page's P/E moved to the latest close. A jump no normal month explains
    is a split or bonus the page hasn't caught up with: keep the page's P/E."""
    if not page_pe or page_pe <= 0:
        return None
    if page_price and last_close and 0.6 <= last_close / page_price <= 1.6:
        return page_pe * last_close / page_price
    return page_pe


def _both(pairs, need_profit: bool = False) -> str | None:
    a, b = pairs
    if a is None:
        return None
    if a[0] <= a[1]:
        return "fail"
    if need_profit and a[0] <= 0:
        return "part"  # a smaller loss
    # A smaller loss the quarter before doesn't make this the second good quarter.
    return "pass" if b is not None and b[0] > b[1] and (not need_profit or b[0] > 0) else "part"


def _checks(s: dict, pe: float | None, median: float | None) -> dict:
    q, y = s.get("q") or {}, s.get("y") or {}
    out: dict[str, str | None] = {}
    out["sales"] = _both(_yoy(q, "sales"))
    out["profit"] = _both(_yoy(q, "profit"), need_profit=True)

    sp, op = _yoy(q, "sales"), _yoy(q, "op")
    m = [(o[0] / x[0], o[1] / x[1]) if o and x and x[0] > 0 and x[1] > 0 else None for o, x in zip(op, sp)]
    out["margin"] = _both(m)

    years = [h for h in _periods(y, "cfo") if _at(y, "profit", h) is not None]
    if years:
        cfo, pat = _at(y, "cfo", years[-1]), _at(y, "profit", years[-1])
        out["cash"] = ("part" if cfo > 0 else "fail") if pat <= 0 else \
            "pass" if cfo >= pat else "part" if cfo >= 0.5 * pat else "fail"
    de = s.get("de")
    if de is not None:
        out["debt"] = "pass" if de <= DE_GOOD else "part" if de <= DE_MAX else "fail"
    inv = _periods(y, "inventory_days")
    if len(inv) >= 2:
        new, old = _at(y, "inventory_days", inv[-1]), _at(y, "inventory_days", inv[-2])
        out["stock"] = "pass" if new <= old else "part" if new <= old * 1.1 else "fail"
    else:
        out["stock"] = "na"  # services: no inventory
    if s.get("loss"):
        out["valuation"] = "fail"
    elif pe and median:
        out["valuation"] = "pass" if pe <= FAIR * median else "part" if pe < STRETCH * median else "fail"
    pr = _periods(s.get("sh") or {}, "promoter")
    if pr:
        now, old = _at(s["sh"], "promoter", pr[-1]), _at(s["sh"], "promoter", pr[-5] if len(pr) >= 5 else pr[0])
        out["promoter"] = "pass" if now >= old - 0.1 else "part" if now >= old - 1 else "fail"
    else:
        out["promoter"] = "na"
    if s.get("lender"):
        out.update({k: "na" for k in LENDER_NA})
    return {k: out.get(k) for k in WEIGHTS}


def _up(pair, need_profit: bool = False) -> bool | None:
    return None if pair is None else pair[0] > pair[1] and (not need_profit or pair[0] > 0)


def _stage(s: dict, stretched: bool) -> str | None:
    q, y = s.get("q") or {}, s.get("y") or {}
    p1, p2 = (_up(x, True) for x in _yoy(q, "profit"))
    s1 = _up(_yoy(q, "sales")[0])
    if p1 is None or s1 is None:
        return None
    if p1 and p2:
        return "Growth already in the price" if stretched else "Growth confirmed"
    if p1:
        return "First better quarter"
    if s1:
        return "Sales up, profit not yet"
    cfo = [_at(y, "cfo", h) for h in _periods(y, "cfo")[-3:]]
    if not s.get("lender") and len(cfo) == 3 and cfo[0] < cfo[1] < cfo[2]:
        return "Only cash improving"
    return "Weakening" if p2 else "Declining"


def evaluate(s: dict | None, pe: float | None = None, median: float | None = None) -> dict:
    """Matrix of one stock. s: screener_company.parse_series()."""
    s = s or {}
    c = _checks(s, pe, median)
    weigh = sum(WEIGHTS[k] for k, v in c.items() if v != "na")
    have = sum(WEIGHTS[k] for k, v in c.items() if v in CREDIT)
    got = sum(WEIGHTS[k] * CREDIT[v] for k, v in c.items() if v in CREDIT)
    enough = weigh > 0 and have / weigh >= MIN_COVERAGE and c["sales"] in CREDIT and c["profit"] in CREDIT
    score = round(100 * got / have) if enough else None
    pp = _yoy(s.get("q") or {}, "profit")
    exit_ = all(x is not None and x[0] < x[1] for x in pp)
    stretched = bool(pe and median and pe >= STRETCH * median)

    flags = []
    q = s.get("q") or {}
    last = (_periods(q, "sales") or [None])[-1]
    pbt, other = _at(q, "pbt", last), _at(q, "other", last)
    if not s.get("lender") and pbt and pbt > 0 and other is not None and other > OTHER_INCOME_MAX * pbt:
        flags.append("much of the latest profit is other income")
    if c["profit"] == "part" and _up(pp[0], True):
        flags.append("only one better quarter so far")

    verdict = "Not enough data" if not enough else "Avoid" if exit_ else "Stretched" if stretched \
        else "Study further" if score >= STUDY_MIN and c["sales"] == c["profit"] == "pass" else "Wait"
    return {"verdict": verdict, "stage": _stage(s, stretched), "score": score,
            "alerts": [a for a, on in (("exit", exit_), ("stretch", stretched)) if on],
            "flags": flags, "lender": bool(s.get("lender")), "quarter": last,
            "checks": {k: c[k] or "none" for k in ORDER}}


def rank(rows: list[dict]) -> list[dict]:
    """Best first: verdict, then score, then RS rating. Adds 'rank'; stocks
    without enough data go last, unranked."""
    rows.sort(key=lambda r: (VERDICTS.index(r["verdict"]), -(r["score"] or 0), -(r.get("rs") or 0), r["symbol"]))
    n = 0
    for r in rows:
        r["rank"] = None
        if r["verdict"] != "Not enough data":
            n += 1
            r["rank"] = n
    return rows


def view(conn, symbols, rs: dict | None = None, today: date | None = None) -> dict:
    """Ranked matrix of the scanner stocks for the public app: no figures."""
    import db
    import screener_company
    rows = []
    for sym in sorted(set(symbols)):
        e = screener_company.entry(sym) or {}
        s, d, med = e.get("series"), e.get("data") or {}, (e.get("pe_hist") or {}).get("median")
        since = (e.get("fetched_at") or "9999")[:10]
        bars = db.daily_prices_since(conn, sym, since)
        pe = pe_now(d.get("Price to Earning") or None, d.get("Current Price") or None, bars[-1][4] if bars else None)
        if s and not is_current(s.get("q") or {}, today or date.today()):
            s = None  # never rate a stock on old quarters
        rows.append({"symbol": sym, "rs": (rs or {}).get(sym), "asof": screener_company.fetched_at(sym),
                     **evaluate(s, pe, med)})
    rank(rows)
    return {"rows": rows, "ranked": sum(r["rank"] is not None for r in rows),
            "labels": LABELS, "weights": WEIGHTS, "order": ORDER}
