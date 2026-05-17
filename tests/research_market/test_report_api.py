import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import json

from src.research_market.api.report_api import app, repo
from src.research_market.schemas import MarketResearchReport
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedMarketResearchReport

client = TestClient(app)

@pytest.fixture
def valid_data():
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

@pytest.fixture
def valid_ai_data(valid_data):
    data = valid_data.copy()
    data["macro_advisory_context"] = {
        "macro_risk_level": "NORMAL",
        "macro_summary": "AI Enhanced Summary",
        "news_risk": "NORMAL",
        "calendar_risk": "NORMAL",
        "combined_reason_codes": [],
        "affected_assets": ["XAUUSD"],
        "top_news_headlines": ["News 1"],
        "detected_topics": ["CPI"],
        "upcoming_high_impact_events": [],
        "bot_v9_advisory": "TRADE_ALLOWED",
        "manual_trading_advisory": "None",
        "final_macro_state": "TRADE_ALLOWED"
    }
    data["ai_macro_advisory"] = {
        "ai_macro_summary": "AI Interpretation",
        "usd_bias": "BULLISH",
        "gold_bias": "BEARISH",
        "btc_bias": "NEUTRAL",
        "risk_sentiment": "MIXED",
        "affected_assets": ["XAUUSD"],
        "bot_v9_advisory": "TRADE_ALLOWED",
        "manual_trading_advisory": "Focus on USD",
        "confidence_score": 85,
        "is_low_confidence": False,
        "source": "AI_ANALYST"
    }
    return data

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "market-research-report-api"
    }

def test_list_ai_macro_reports(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "reports_dir", tmp_path)
    (tmp_path / "report1.json").touch()
    (tmp_path / "ai_macro_report.json").touch()
    
    response = client.get("/ai-macro-reports")
    assert response.status_code == 200
    assert response.json() == ["ai_macro_report.json"]

def test_get_latest_ai_macro_report(monkeypatch, tmp_path, valid_ai_data):
    monkeypatch.setattr(repo, "reports_dir", tmp_path)
    with open(tmp_path / "ai_macro_a.json", "w") as f:
        json.dump(valid_ai_data, f)
        
    response = client.get("/ai-macro-reports/latest")
    assert response.status_code == 200
    data = response.json()
    assert "macro_advisory_context" in data
    assert "ai_macro_advisory" in data
    assert data["ai_macro_advisory"]["usd_bias"] == "BULLISH"

def test_get_specific_ai_macro_report(monkeypatch, tmp_path, valid_ai_data):
    monkeypatch.setattr(repo, "reports_dir", tmp_path)
    with open(tmp_path / "ai_macro_v9.json", "w") as f:
        json.dump(valid_ai_data, f)
        
    response = client.get("/ai-macro-reports/ai_macro_v9.json")
    assert response.status_code == 200
    assert response.json()["session"] == "LONDON"

def test_ai_report_missing_returns_404(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "reports_dir", tmp_path)
    response = client.get("/ai-macro-reports/non_existent.json")
    assert response.status_code == 404

def test_invalid_ai_report_returns_422(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "reports_dir", tmp_path)
    with open(tmp_path / "ai_macro_bad.json", "w") as f:
        json.dump({"bad": "data"}, f)
        
    response = client.get("/ai-macro-reports/ai_macro_bad.json")
    assert response.status_code == 422
    assert "validation failed" in response.json()["detail"].lower()

def test_path_traversal_ai_rejected():
    response = client.get("/ai-macro-reports/..%2F..%2Fsecret.json")
    assert response.status_code == 404 # FastAPI safety

def test_unsupported_methods_rejected_ai():
    assert client.post("/ai-macro-reports/latest").status_code == 405
    assert client.put("/ai-macro-reports/latest").status_code == 405
    assert client.delete("/ai-macro-reports/latest").status_code == 405

def test_preserves_original_fields(monkeypatch, tmp_path, valid_ai_data):
    monkeypatch.setattr(repo, "reports_dir", tmp_path)
    with open(tmp_path / "ai_macro_test.json", "w") as f:
        json.dump(valid_ai_data, f)
        
    response = client.get("/ai-macro-reports/ai_macro_test.json")
    data = response.json()
    assert data["decisions"][0]["bot_v9_permission"] == "ALLOW_BUY_ONLY"
    assert data["decisions"][0]["final_decision"] == "TRADE_ALLOWED"
    assert "HIGH_IMPACT_NEWS_SOON" in data["decisions"][0]["no_trade_if"]
