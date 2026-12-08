"""Decide whether a scheduled run should scan, and for which slot.

GitHub starts scheduled runs hours late, so the workflow fires every 15
minutes and this picks by the actual time instead: the first run inside a
slot's window scans for that slot, every other run exits in seconds.
Writes slot=<slot or empty> to $GITHUB_OUTPUT.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import db

IST = timezone(timedelta(hours=5, minutes=30))
# IST. 9 Dec 2026: 09:20 (records the buys / sells at the open), 11:00, 13:00 and
# 14:45 (intraday previews: signals still forming), 15:45 (the main run, after the
# 15:30 close: final signals on completed candles for tomorrow's open, and the
# daily breadth / Stockbee / highs-lows / RS download for the same evening).
# Was 10:00 / 13:00 / 15:00 (from 9 Nov 2026).
SLOTS = ("09:20", "11:00", "13:00", "14:45", "15:45")
# Each slot stays open until the next one starts (the last until 20:00), so a
# scheduled run that GitHub starts hours late still scans. With a 90-minute
# window most slots were missed in Oct 2026 (no scan at all on some days).
DAY_END = "20:00"


def current_slot(now: datetime) -> str | None:
    if now.weekday() >= 5:
        return None
    marks = [*SLOTS, DAY_END]
    for s, nxt in zip(marks, marks[1:]):
        start = now.replace(hour=int(s[:2]), minute=int(s[3:]), second=0, microsecond=0)
        end = now.replace(hour=int(nxt[:2]), minute=int(nxt[3:]), second=0, microsecond=0)
        if start <= now < end:
            return f"{now:%Y-%m-%d} {s}"
    return None


def main() -> None:
    slot = current_slot(datetime.now(IST))
    if slot:
        conn = db.connect()
        if db.slot_done(conn, slot):
            slot = None
        conn.close()
    print(f"slot={slot or '(none)'}")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a") as f:
            f.write(f"slot={slot or ''}\n")


if __name__ == "__main__":
    main()
