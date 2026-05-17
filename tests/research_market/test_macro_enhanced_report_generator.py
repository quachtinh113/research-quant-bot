import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from src.research_market.schemas import MarketResearchReport, RiskMode, FinalDecision
from src.research_market.news.news_schema import NewsHeadline
from src.research_market.calendar.economic_calendar_schema import EconomicEvent
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedReportGenerator
from src.research_market.ai.ai_advisory_schema import AIAdvisoryOutput, Sentiment, RiskSentiment

@pytest.fixture
def generator():
    return MacroEnhancedReportGenerator()

@pytest.fixture
def base_report():
    path = Path("sample_reports/valid_market_research_report.json")
    with open(path, "r") as f:
        data = json.load(f)
    return MarketResearchReport(**data)

@pytest.fixture
def sample_news():
    path = Path("sample_news/mt5_fxstreet_headlines.json")
    with open(path, "r") as f:
        data = json.load(f)
    return [NewsHeadline(**item) for item in data]

@pytest.fixture
def sample_calendar():
    path = Path("sample_calendar/economic_calendar_sample.json")
    with open(path, "r") as f:
        data = json.load(f)
    return [EconomicEvent(**item) for item in data]

@patch("src.research_market.ai.ai_macro_analyst.AIMacroAnalyst.analyze")
def test_generate_with_ai_success(mock_analyze, generator, base_report, sample_news, sample_calendar):
    mock_analyze.return_value = AIAdvisoryOutput(
        ai_macro_summary="Bullish trend confirmed by AI.",
        usd_bias=Sentiment.BULLISH,
        gold_bias=Sentiment.BEARISH,
        btc_bias=Sentiment.BULLISH,
        risk_sentiment=RiskSentiment.RISK_ON,
        affected_assets=["XAUUSD", "BTCUSD"],
        bot_v9_advisory="TRADE_ALLOWED",
        manual_trading_advisory="Aggressive buy.",
        confidence_score=90,
        is_low_confidence=False,
        source="TEST_MOCK"
    )
    
    report = generator.generate(base_report, sample_news, sample_calendar, enable_ai=True)
    
    assert report.ai_macro_advisory is not None
    assert report.ai_macro_advisory.confidence_score == 90
    assert report.ai_macro_advisory.source == "TEST_MOCK"
    # Verify preservation of rule-based context
    assert report.macro_advisory_context is not None

@patch("src.research_market.ai.ai_macro_analyst.AIMacroAnalyst.analyze")
def test_ai_fallback_on_error(mock_analyze, generator, base_report, sample_news, sample_calendar):
    mock_analyze.side_effect = Exception("API Timeout")
    
    report = generator.generate(base_report, sample_news, sample_calendar, enable_ai=True)
    
    assert report.ai_macro_advisory is not None
    assert "Analysis failed: API Timeout" in report.ai_macro_advisory.ai_macro_summary
    assert report.ai_macro_advisory.confidence_score == 0

@patch("src.research_market.ai.ai_macro_analyst.AIMacroAnalyst.analyze")
def test_low_confidence_ai_preserves_risk(mock_analyze, generator, base_report, sample_news, sample_calendar):
    # Setup: Rule-based risk is REDUCED_SIZE (from CPI news in sample_news)
    # AI returns low confidence but Bullish/Trade Allowed
    mock_analyze.return_value = AIAdvisoryOutput(
        ai_macro_summary="Bullish speculative.",
        usd_bias=Sentiment.BULLISH,
        gold_bias=Sentiment.BEARISH,
        btc_bias=Sentiment.BULLISH,
        risk_sentiment=RiskSentiment.RISK_ON,
        affected_assets=["XAUUSD"],
        bot_v9_advisory="TRADE_ALLOWED",
        manual_trading_advisory="Buy.",
        confidence_score=50, # LOW
        is_low_confidence=True,
        source="TEST_MOCK"
    )
    
    report = generator.generate(base_report, sample_news, sample_calendar, enable_ai=True)
    
    assert report.ai_macro_advisory.is_low_confidence is True
    assert "AI LOW CONFIDENCE" in report.ai_macro_advisory.bot_v9_advisory
    # Final Decision in base_report should remain untouched
    assert report.decisions[0].final_decision == base_report.decisions[0].final_decision

def test_save_ai_enhanced_report_sample(generator, base_report, sample_news, sample_calendar):
    # Use a dummy AI response for the sample file
    with patch("src.research_market.ai.ai_macro_analyst.AIMacroAnalyst.analyze") as mock_analyze:
        mock_analyze.return_value = AIAdvisoryOutput(
            ai_macro_summary="Market shows mixed signals with USD strengthening on CPI data while JPY serves as safe haven.",
            usd_bias=Sentiment.BULLISH,
            gold_bias=Sentiment.CAUTION,
            btc_bias=Sentiment.NEUTRAL,
            risk_sentiment=RiskSentiment.MIXED,
            affected_assets=["XAUUSD", "EURUSD", "USDJPY", "BTCUSD"],
            bot_v9_advisory="REDUCE_SIZE",
            manual_trading_advisory="Focus on USD strength but watch for safe-haven flows.",
            confidence_score=85,
            is_low_confidence=False,
            source="AI_ANALYST_V1_MOCK"
        )
        
        report = generator.generate(base_report, sample_news, sample_calendar, enable_ai=True)
        output_path = Path("sample_reports/ai_macro_enhanced_market_research_report.json")
        
        with open(output_path, "w") as f:
            json.dump(report.model_dump(), f, indent=2)
            
    assert output_path.exists()

def test_generate_enhanced_report_success(generator, base_report, sample_news, sample_calendar):
    report = generator.generate(base_report, sample_news, sample_calendar)
    
    assert report.timestamp == base_report.timestamp
    assert report.session == base_report.session
    assert len(report.decisions) == len(base_report.decisions)
    
    # Verify preservation of original decision fields
    for i, dec in enumerate(report.decisions):
        orig = base_report.decisions[i]
        assert dec.symbol == orig.symbol
        assert dec.bot_v9_permission == orig.bot_v9_permission
        assert dec.final_decision == orig.final_decision
        assert dec.no_trade_if == orig.no_trade_if

    # Verify macro enrichment
    assert len(report.macro_advisory_context.top_news_headlines) > 0
    assert len(report.macro_advisory_context.affected_assets) > 0
    assert "XAUUSD" in report.macro_advisory_context.affected_assets

def test_deterministic_output(generator, base_report, sample_news, sample_calendar):
    r1 = generator.generate(base_report, sample_news, sample_calendar)
    r2 = generator.generate(base_report, sample_news, sample_calendar)
    
    assert r1.model_dump_json() == r2.model_dump_json()

def test_calendar_no_trade_preservation(generator, base_report, sample_news):
    # Create an event very close to report timestamp to trigger NO_TRADE
    event = EconomicEvent(
        event_name="FOMC Interest Rate Decision",
        currency="USD",
        timestamp=base_report.timestamp, # Happening EXACTLY at report time
        impact="HIGH_IMPACT",
        source="Test"
    )
    
    report = generator.generate(base_report, sample_news, [event])
    
    assert report.macro_advisory_context.final_macro_state == FinalDecision.NO_TRADE
    assert "NO_TRADE_BEFORE_EVENT" in report.macro_advisory_context.bot_v9_advisory

def test_save_sample_enhanced_report(generator, base_report, sample_news, sample_calendar):
    # This test also saves the sample for inspection as requested
    report = generator.generate(base_report, sample_news, sample_calendar)
    output_path = Path("sample_reports/macro_enhanced_market_research_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w") as f:
        json.dump(report.model_dump(), f, indent=2)
    
    assert output_path.exists()
