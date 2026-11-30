import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import db  # noqa: E402


def test_retired_scanner_left_out_of_breakouts():
    conn = sqlite3.connect(":memory:")
    conn.executescript(db.SCHEMA)
    db._migrate(conn)
    for sc in ("Bullish_Scanner", "Wkly_upswing"):
        conn.execute("INSERT INTO breakouts (run_id, scanner_name, symbol, detected_at, row_json, kind) "
                     "VALUES (1, ?, 'AAA', '2026-11-30T04:00:00+00:00', '{}', 'fresh')", (sc,))
    names = [e["scanner_name"] for e in db.breakouts_since(conn, "2026-01-01")]
    assert names == ["Bullish_Scanner"]


def test_industry_maps_to_backtest_sectors():
    import export_dashboard as ed
    assert ed.sector_from_industry("Banks - public sector") == "Bank"
    assert ed.sector_from_industry("construction") == "Realty"
    assert ed.sector_from_industry("Cigarettes") == "FMCG"
    assert ed.sector_from_industry("trading") == "Trading"
    assert ed.sector_from_industry(None) == ed.UNCLASSIFIED
