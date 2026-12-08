"""Your public Screener.in screens, read into the app's Fundamentals section.

Each screen in SCREENS is read page by page (?page=N, a few seconds apart) at
most once every REFRESH_HOURS, and stored with all its columns in
data/screener_screens.json. Like data/screener_cache.json, that file is
git-ignored and carried between runs in GitHub's private Actions cache:
Screener's terms allow personal viewing only and forbid copying or public
display of its figures. The public app therefore shows only which companies
the screen lists (name, NSE/BSE code, a link to Screener), plus the bot's own
facts about them (RS rating, on a scanner today, held in the paper book).

9 Dec 2026: Hitting_Highs (screen 788918), made public by its owner. Its query
(at the time): price within 20% of the 52-week high, market cap 100-50,000 Cr,
ROCE > 10, OPM > 4, debt/equity < 1.2, no pledge, promoter > 50%, profit
growth > 40% or quarterly YoY profit > 100%, debtor days < 140, P/E < 35,
relative strength > 80, 9-month return > 0, 1-year traded value > 10 Cr.
"""

from __future__ import annotations

import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "screener_screens.json"
SCREENS = {"Hitting_Highs": "https://www.screener.in/screens/788918/hitting_highs/"}
REFRESH_HOURS = 6
DELAY_S = 3
MAX_PAGES = 20
UA = "Mozilla/5.0 (compatible; personal-scanner-bot)"


def parse(html: str) -> tuple[list[dict], int]:
    """(rows, number of pages) of one screen results page."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    t = soup.find("table", class_="data-table")
    rows, heads = [], []
    if t is not None:
        for tr in t.find_all("tr"):
            ths = tr.find_all("th")
            if ths:  # header row (Screener repeats it every few rows)
                heads = [th.get("data-tooltip") or th.get_text(" ", strip=True) for th in ths]
                continue
            tds = tr.find_all("td")
            a = tr.find("a", href=re.compile(r"^/company/"))
            if not tds or a is None or not heads:
                continue
            code = a["href"].strip("/").split("/")[1]
            vals = {h: td.get_text(" ", strip=True) for h, td in zip(heads, tds)}
            vals.pop("S.No.", None)
            vals.pop("Company", None)
            rows.append({"name": a.get_text(" ", strip=True), "code": code, "values": vals})
    m = re.search(r"page\s+\d+\s+of\s+(\d+)", soup.get_text(" ", strip=True), re.I)
    return rows, int(m.group(1)) if m else 1


def fetch_screen(url: str, get=None, sleep=time.sleep) -> list[dict]:
    if get is None:
        import requests
        get = lambda u: requests.get(u, headers={"User-Agent": UA}, timeout=30)  # noqa: E731
    out, page, pages = [], 1, 1
    while page <= min(pages, MAX_PAGES):
        if page > 1:
            sleep(DELAY_S)
        r = get(url if page == 1 else f"{url}?page={page}")
        r.raise_for_status()
        rows, pages = parse(r.text)
        out += rows
        page += 1
    return out


def _load() -> dict:
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def refresh(get=None, sleep=time.sleep, now: datetime | None = None, force: bool = False) -> dict[str, int]:
    """Re-read screens older than REFRESH_HOURS. Returns {screen: rows} for those read."""
    now = now or datetime.now(timezone.utc)
    data, done = _load(), {}
    for name, url in SCREENS.items():
        e = data.get(name)
        if e and not force and now - datetime.fromisoformat(e["fetched_at"]) < timedelta(hours=REFRESH_HOURS):
            continue
        try:
            rows = fetch_screen(url, get, sleep)
        except Exception as ex:  # keep the last good copy
            print(f"  {name}: not read ({ex})")
            continue
        data[name] = {"url": url, "fetched_at": now.isoformat(timespec="minutes"), "rows": rows}
        done[name] = len(rows)
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return done


def view(rs: dict | None = None, on_scanner: set | None = None, held: set | None = None) -> list[dict]:
    """For the public app: names and codes only, plus the bot's own facts."""
    rs, on_scanner, held = rs or {}, on_scanner or set(), held or set()
    out = []
    for name, e in _load().items():
        out.append({"screen": name.replace("_", " "), "url": e["url"], "fetched_at": e["fetched_at"],
                    "stocks": [{"name": r["name"], "code": r["code"], "rs": rs.get(r["code"]),
                                "scanner": r["code"] in on_scanner, "held": r["code"] in held}
                               for r in e["rows"]]})
    return out


def main() -> None:
    done = refresh()
    print("Screener screens: " + (", ".join(f"{k} {v} stocks" for k, v in done.items()) or "up to date"))


if __name__ == "__main__":
    main()
