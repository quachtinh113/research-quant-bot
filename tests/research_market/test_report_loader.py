import pytest
import json
import tempfile
from pathlib import Path
from pydantic import ValidationError

from src.research_market.dashboard.report_loader import load_market_research_report
from src.research_market.schemas import MarketResearchReport

@pytest.fixture
def valid_report_json():
    return {
        "timestamp": "2026-05-09T10:00:00Z",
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
            "summary": "Valid summary"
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
                "manual_plan": {
                    "bias": "BUY",
                    "dca_permission": "MAX_1_LAYER",
                    "do_not_trade_if": []
                },
                "risk_mode": "NORMAL",
                "dca_permission": "MAX_1_LAYER",
                "no_trade_if": ["HIGH_IMPACT_NEWS_SOON"],
                "final_decision": "TRADE_ALLOWED"
            }
        ]
    }

def test_missing_file_is_handled():
    with pytest.raises(FileNotFoundError):
        load_market_research_report("non_existent_file.json")

def test_invalid_json_format():
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write("{ invalid json")
        path = f.name
    
    try:
        with pytest.raises(ValueError, match="Invalid JSON format"):
            load_market_research_report(path)
    finally:
        Path(path).unlink()

def test_invalid_schema_raises_validation_error():
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        json.dump({"session": "INVALID"}, f)
        path = f.name
        
    try:
        with pytest.raises(ValidationError):
            load_market_research_report(path)
    finally:
        Path(path).unlink()

def test_valid_json_loads_successfully_and_returns_object(valid_report_json):
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        json.dump(valid_report_json, f)
        path = f.name
        
    try:
        report = load_market_research_report(path)
        assert isinstance(report, MarketResearchReport)
        assert report.session == "LONDON"
        assert report.decisions[0].symbol == "XAUUSD"
    finally:
        Path(path).unlink()

def test_loader_does_not_mutate_data(valid_report_json):
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        json.dump(valid_report_json, f)
        path = f.name
        
    try:
        report = load_market_research_report(path)
        assert report.decisions[0].confidence_score == 80
        # No mutations done by the loader
    finally:
        Path(path).unlink()

def test_no_trade_reason_codes_are_preserved(valid_report_json):
    valid_report_json["decisions"][0]["no_trade_if"] = ["RISK_ENGINE_BLOCKED", "W1_D1_CONFLICT"]
    
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        json.dump(valid_report_json, f)
        path = f.name
        
    try:
        report = load_market_research_report(path)
        reasons = [r.value for r in report.decisions[0].no_trade_if]
        assert "RISK_ENGINE_BLOCKED" in reasons
        assert "W1_D1_CONFLICT" in reasons
    finally:
        Path(path).unlink()
