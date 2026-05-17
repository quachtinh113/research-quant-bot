import pytest
import tempfile
import json
from pathlib import Path
from src.research_market.api.report_repository import ReportRepository
from src.research_market.schemas import MarketResearchReport
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedMarketResearchReport

@pytest.fixture
def repo_dir():
    with tempfile.TemporaryDirectory() as d:
        yield d

@pytest.fixture
def repo(repo_dir):
    return ReportRepository(repo_dir)

@pytest.fixture
def valid_report_data():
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
def valid_ai_report_data(valid_report_data):
    data = valid_report_data.copy()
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

def test_list_reports_filters_ai(repo, repo_dir, valid_report_data, valid_ai_report_data):
    p1 = Path(repo_dir) / "report1.json"
    p2 = Path(repo_dir) / "ai_macro_report.json"
    
    with open(p1, "w") as f:
        json.dump(valid_report_data, f)
    with open(p2, "w") as f:
        json.dump(valid_ai_report_data, f)
        
    reports = repo.list_reports()
    assert "report1.json" in reports
    assert "ai_macro_report.json" not in reports # Should be filtered by list_reports
    
    ai_reports = repo.list_ai_macro_reports()
    assert "ai_macro_report.json" in ai_reports
    assert "report1.json" not in ai_reports

def test_get_report_success(repo, repo_dir, valid_report_data):
    p1 = Path(repo_dir) / "report_valid.json"
    with open(p1, "w") as f:
        json.dump(valid_report_data, f)
        
    report = repo.get_report("report_valid.json")
    assert isinstance(report, MarketResearchReport)
    assert report.session == "LONDON"

def test_get_ai_macro_report_success(repo, repo_dir, valid_ai_report_data):
    p1 = Path(repo_dir) / "ai_macro_valid.json"
    with open(p1, "w") as f:
        json.dump(valid_ai_report_data, f)
        
    report = repo.get_ai_macro_report("ai_macro_valid.json")
    assert isinstance(report, MacroEnhancedMarketResearchReport)
    assert report.ai_macro_advisory.usd_bias.value == "BULLISH"

def test_get_report_path_traversal(repo):
    with pytest.raises(PermissionError):
        repo.get_report("../../../../.env")

def test_get_report_missing_file(repo):
    with pytest.raises(FileNotFoundError):
        repo.get_report("non_existent.json")

def test_get_latest_ai_macro_report(repo, repo_dir, valid_ai_report_data):
    p1 = Path(repo_dir) / "ai_macro_a.json"
    p2 = Path(repo_dir) / "ai_macro_b.json"
    
    with open(p1, "w") as f:
        json.dump(valid_ai_report_data, f)
    with open(p2, "w") as f:
        json.dump(valid_ai_report_data, f)
        
    report = repo.get_latest_ai_macro_report()
    assert isinstance(report, MacroEnhancedMarketResearchReport)
    assert "ai_macro_b.json" in repo.list_ai_macro_reports()[0]
