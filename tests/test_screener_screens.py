import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import screener_screens as ss  # noqa: E402

PAGE = (Path(__file__).parent / "fixtures" / "screener_screen_page.html").read_text(encoding="utf-8")


class _R:
    def __init__(self, text):
        self.text, self.status_code = text, 200

    def raise_for_status(self):
        pass


def test_parse_rows_codes_and_pages():
    rows, pages = ss.parse(PAGE)
    assert pages == 2
    assert [r["code"] for r in rows] == ["APLLTD", "NITINSPIN"]       # repeated header row skipped
    assert rows[0]["name"] == "Alembic Pharma"
    assert rows[1]["values"] == {"Current Price": "738", "Price to Earning": "15.6", "High price": "760"}


def test_fetch_reads_every_page():
    urls = []
    def get(u):
        urls.append(u)
        return _R(PAGE)
    rows = ss.fetch_screen("https://x/screens/1/a/", get, sleep=lambda s: None)
    assert urls == ["https://x/screens/1/a/", "https://x/screens/1/a/?page=2"] and len(rows) == 4


def test_refresh_respects_age_and_view_hides_figures(tmp_path, monkeypatch):
    monkeypatch.setattr(ss, "FILE", tmp_path / "s.json")
    monkeypatch.setattr(ss, "SCREENS", {"Hitting_Highs": "https://x/screens/1/a/"})
    calls = []
    def get(u):
        calls.append(u)
        return _R(PAGE.replace("page 1 of 2", "page 1 of 1"))
    now = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
    assert ss.refresh(get, lambda s: None, now) == {"Hitting_Highs": 2}
    assert ss.refresh(get, lambda s: None, now + timedelta(hours=1)) == {} and len(calls) == 1
    v = ss.view(rs={"NITINSPIN": 91}, on_scanner={"APLLTD"}, held={"NITINSPIN"})
    s = v[0]["stocks"]
    assert v[0]["screen"] == "Hitting Highs" and s[1] == {"name": "Nitin Spinners", "code": "NITINSPIN", "rs": 91,
                                                          "scanner": False, "held": True}
    assert "values" not in str(v)                                     # no Screener figures in the public app
