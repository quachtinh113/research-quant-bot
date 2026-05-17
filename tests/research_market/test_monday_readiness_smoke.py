import pytest
import json
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from scripts.build_macro_advisory_from_snapshots import build_report
from scripts.run_daily_market_advisory import run_daily_advisory, get_report_path

@pytest.fixture
def monday_env_setup(tmp_path, monkeypatch):
    # Mock project_root to use tmp_path
    monkeypatch.setattr("scripts.build_macro_advisory_from_snapshots.project_root", tmp_path)
    monkeypatch.setattr("scripts.run_daily_market_advisory.project_root", tmp_path)
    
    # Create structure
    (tmp_path / "data" / "inbox" / "news").mkdir(parents=True)
    (tmp_path / "data" / "inbox" / "calendar").mkdir(parents=True)
    (tmp_path / "reports").mkdir()
    (tmp_path / "sample_reports").mkdir()
    
    # 1. Create base technical report
    base_report = {
        "timestamp": "2026-05-10T10:00:00Z",
        "session": "LONDON",
        "macro_context": {
            "macro_regime": "TRENDING",
            "dxy_bias": "SELL",
            "us10y_bias": "NEUTRAL",
            "gold_macro_bias": "BUY",
            "forex_macro_bias": "SELL",
            "btc_macro_bias": "BUY",
            "risk_level": "NORMAL",
            "high_impact_news": False,
            "summary": "Monday Base"
        },
        "decisions": [
            {
                "symbol": "XAUUSD",
                "macro_bias": "BUY",
                "w1_bias": "BUY",
                "d1_bias": "BUY",
                "h1_regime": "TREND_MODE",
                "m15_condition": "WAIT",
                "final_bias": "BUY",
                "confidence_score": 90,
                "bot_v9_permission": "ALLOW_BUY_ONLY",
                "manual_plan": {"bias": "BUY", "dca_permission": "MAX_1_LAYER", "do_not_trade_if": []},
                "risk_mode": "NORMAL",
                "dca_permission": "MAX_1_LAYER",
                "no_trade_if": ["HIGH_IMPACT_NEWS_SOON"],
                "final_decision": "TRADE_ALLOWED"
            }
        ]
    }
    with open(tmp_path / "sample_reports" / "valid_market_research_report.json", "w") as f:
        json.dump(base_report, f)
        
    # 2. Add News Snapshot
    news_item = {
        "headline": "Monday Morning Gold Surge",
        "timestamp": "2026-05-11T06:00:00Z",
        "source": "MT5",
        "category": "Macro"
    }
    with open(tmp_path / "data" / "inbox" / "news" / "monday_news.json", "w") as f:
        json.dump([news_item], f)
        
    # 3. Add Calendar Snapshot
    cal_event = {
        "event_name": "Monday Opening Volatility",
        "currency": "USD",
        "timestamp": "2026-05-11T08:00:00Z",
        "impact": "HIGH_IMPACT",
        "source": "ForexFactory"
    }
    with open(tmp_path / "data" / "inbox" / "calendar" / "monday_cal.json", "w") as f:
        json.dump([cal_event], f)
        
    return tmp_path

def test_monday_readiness_full_flow(monday_env_setup, capsys):
    tmp_path = monday_env_setup
    
    # STEP 1: Build macro report from snapshots
    print("\n--- STEP 1: Building Macro Report ---")
    build_report()
    
    latest_report_path = tmp_path / "reports" / "latest_ai_macro_market_research_report.json"
    assert latest_report_path.exists(), "Latest report JSON should be created"
    
    with open(latest_report_path, "r") as f:
        report_data = json.load(f)
        assert "macro_advisory_context" in report_data
        assert "ai_macro_advisory" in report_data
        # Verify preservation
        assert report_data["decisions"][0]["bot_v9_permission"] == "ALLOW_BUY_ONLY"
        assert report_data["decisions"][0]["final_decision"] == "TRADE_ALLOWED"

    # STEP 2: Verify Daily Runner loads the latest report
    print("--- STEP 2: Running Daily Advisory Dry-Run ---")
    run_daily_advisory(["--dry-run"])
    
    captured = capsys.readouterr()
    print(captured.out) # Print to see in failure
    
    # Check output for priority loading
    assert "Loading report: latest_ai_macro_market_research_report.json" in captured.out
    
    # Check for all required sections in preview
    assert "ADVISORY PREVIEW" in captured.out
    assert "MARKET RESEARCH REPORT" in captured.out
    assert "MACRO NEWS CONTEXT" in captured.out
    assert "AI MACRO ADVISORY" in captured.out
    assert "Monday Morning Gold Surge" in captured.out
    assert "Monday Opening Volatility" in captured.out
    assert "ALLOW_BUY_ONLY" in captured.out
    assert "TRADE_ALLOWED" in captured.out
    assert "HIGH_IMPACT_NEWS_SOON" in captured.out

def test_safety_constraints():
    import sys
    forbidden = ["MetaTrader5", "binance", "src.execution"]
    for mod in forbidden:
        assert mod not in sys.modules or not sys.modules[mod]

def test_dry_run_no_telegram_call(monday_env_setup):
    with patch("src.research_market.telegram_sender.TelegramSender.send") as mock_send:
        # Should work without env and without calling send
        run_daily_advisory(["--dry-run"])
        mock_send.assert_not_called()
