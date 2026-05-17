import pytest
import json
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from scripts.build_macro_advisory_from_snapshots import build_report

@pytest.fixture
def workspace_setup(tmp_path, monkeypatch):
    # Mock project_root
    monkeypatch.setattr("scripts.build_macro_advisory_from_snapshots.project_root", tmp_path)
    
    # Create structure
    (tmp_path / "data" / "inbox" / "news").mkdir(parents=True)
    (tmp_path / "data" / "inbox" / "calendar").mkdir(parents=True)
    (tmp_path / "reports").mkdir()
    (tmp_path / "sample_reports").mkdir()
    
    # Create base report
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
            "summary": "Base"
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
                "confidence_score": 80,
                "bot_v9_permission": "ALLOW_BUY_ONLY",
                "manual_plan": {"bias": "BUY", "dca_permission": "MAX_1_LAYER", "do_not_trade_if": []},
                "risk_mode": "NORMAL",
                "dca_permission": "MAX_1_LAYER",
                "no_trade_if": ["HIGH_IMPACT_NEWS_SOON"],
                "final_decision": "TRADE_ALLOWED"
            }
        ]
    }
    
    base_path = tmp_path / "sample_reports" / "valid_market_research_report.json"
    with open(base_path, "w") as f:
        json.dump(base_report, f)
        
    return tmp_path, base_report

def test_build_report_success(workspace_setup):
    tmp_path, _ = workspace_setup
    
    # Add news snapshot
    news_item = {
        "headline": "Gold shines",
        "timestamp": "2026-05-10T10:00:00Z",
        "source": "MT5",
        "category": "Macro"
    }
    with open(tmp_path / "data" / "inbox" / "news" / "n1.json", "w") as f:
        json.dump([news_item], f)
        
    build_report()
    
    output_path = tmp_path / "reports" / "latest_ai_macro_market_research_report.json"
    assert output_path.exists()
    
    with open(output_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert "ai_macro_advisory" in data
        assert data["decisions"][0]["symbol"] == "XAUUSD"
        assert data["decisions"][0]["bot_v9_permission"] == "ALLOW_BUY_ONLY"

def test_build_report_data_missing_fallback(workspace_setup, capsys):
    tmp_path, _ = workspace_setup
    # Empty inbox
    
    build_report()
    
    output_path = tmp_path / "reports" / "latest_ai_macro_market_research_report.json"
    assert output_path.exists()
    
    with open(output_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        assert "DATA_MISSING" in data["macro_advisory_context"]["macro_summary"]
        assert data["macro_advisory_context"]["bot_v9_advisory"] == "WAIT_CONFIRMATION"
        assert "DATA_MISSING" in data["macro_advisory_context"]["combined_reason_codes"]

def test_preserves_base_decisions(workspace_setup):
    tmp_path, base_report = workspace_setup
    
    build_report()
    
    output_path = tmp_path / "reports" / "latest_ai_macro_market_research_report.json"
    with open(output_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        decision = data["decisions"][0]
        assert decision["bot_v9_permission"] == "ALLOW_BUY_ONLY"
        assert decision["final_decision"] == "TRADE_ALLOWED"
        assert "HIGH_IMPACT_NEWS_SOON" in decision["no_trade_if"]

def test_no_mt5_binance_imports():
    import sys
    # Already checked in hardening but keep for pipeline
    forbidden = ["MetaTrader5", "binance", "src.execution"]
    for mod in forbidden:
        assert mod not in sys.modules or not sys.modules[mod]

def test_no_telegram_sender_call():
    with patch("src.research_market.telegram_sender.TelegramSender.send") as mock_send:
        build_report()
        mock_send.assert_not_called()
