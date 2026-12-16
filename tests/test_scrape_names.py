import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from scrape_dashboard import match_names  # noqa: E402

NAMES = ["63_30_daily", "Bullish_Scanner", "Wkly_upswing"]


def test_names_follow_titles_not_position():
    assert match_names(["Bullish_Scanner", "Wkly_upswing", "63_30_daily"], NAMES) == \
        ["Bullish_Scanner", "Wkly_upswing", "63_30_daily"]


def test_missing_widget_is_left_out():
    assert match_names([None, "Bullish_Scanner", "Wkly_upswing"], NAMES) == [None, "Bullish_Scanner", "Wkly_upswing"]


def test_untrusted_titles_fall_back():
    assert match_names([None, None], NAMES) is None
    assert match_names(["Bullish_Scanner", "Bullish_Scanner"], NAMES) is None


def test_renamed_widget_keeps_internal_name():
    from scrape_dashboard import DEFAULT_SCANNER_NAMES, internal_name
    assert DEFAULT_SCANNER_NAMES == ["ema6330", "sma_high20", "Bullish_Scanner"]
    assert internal_name("ema6330") == "63_30_daily"
    assert internal_name("sma_high20") == "U_Reclaim"
    assert internal_name("Trend_Cross") == "63_30_daily"
    assert internal_name("Leader_Entry") == "Bullish_Scanner"
    assert internal_name("Bullish_Scanner") == "Bullish_Scanner"
    assert internal_name("U_Reclaim") == "U_Reclaim"
    assert internal_name("Dip_Watch") == "Dip_Watch"
