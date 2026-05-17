import pytest
from src.research_market.schemas import (
    MarketResearchReport, MacroContext, SymbolResearchDecision, 
    Bias, BotV9Permission, FinalDecision, Regime, RiskMode, 
    DCAPermission, ReasonCode, ManualTradingPlan
)
from src.research_market.telegram_formatter import TelegramFormatter
from src.research_market.news.news_schema import NewsImpact, NewsTopic
from src.research_market.news.news_context_builder import AggregatedNewsContext
from src.research_market.ai.ai_advisory_schema import AIAdvisoryOutput, Sentiment, RiskSentiment

@pytest.fixture
def base_report():
    macro = MacroContext(
        macro_regime="TRENDING",
        dxy_bias=Bias.BUY,
        us10y_bias=Bias.BUY,
        gold_macro_bias=Bias.SELL,
        forex_macro_bias=Bias.BUY,
        btc_macro_bias=Bias.SELL,
        risk_level=RiskMode.NORMAL,
        summary="Test summary"
    )
    dec = SymbolResearchDecision(
        symbol="EURUSD",
        macro_bias=Bias.BUY,
        w1_bias=Bias.BUY,
        d1_bias=Bias.BUY,
        h1_regime=Regime.TREND_MODE,
        m15_condition="NONE",
        final_bias=Bias.BUY,
        confidence_score=90,
        bot_v9_permission=BotV9Permission.ALLOW_BUY_ONLY,
        manual_plan=ManualTradingPlan(bias=Bias.BUY, dca_permission=DCAPermission.MAX_1_LAYER, do_not_trade_if=[]),
        risk_mode=RiskMode.NORMAL,
        dca_permission=DCAPermission.MAX_1_LAYER,
        no_trade_if=[],
        final_decision=FinalDecision.TRADE_ALLOWED
    )
    return MarketResearchReport(
        timestamp="2026-05-10T10:00:00Z",
        session="NEW_YORK",
        macro_context=macro,
        decisions=[dec]
    )

def test_telegram_formatter_highlights_no_trade():
    macro = MacroContext(
        macro_regime="MIXED",
        dxy_bias=Bias.NEUTRAL,
        us10y_bias=Bias.NEUTRAL,
        gold_macro_bias=Bias.NEUTRAL,
        forex_macro_bias=Bias.NEUTRAL,
        btc_macro_bias=Bias.NEUTRAL,
        risk_level=RiskMode.BLOCKED,
        summary="Test blocked"
    )
    
    manual = ManualTradingPlan(
        bias=Bias.NO_TRADE,
        dca_permission=DCAPermission.BLOCKED,
        do_not_trade_if=[]
    )
    
    dec = SymbolResearchDecision(
        symbol="EURUSD",
        macro_bias=Bias.NEUTRAL,
        w1_bias=Bias.NEUTRAL,
        d1_bias=Bias.NEUTRAL,
        h1_regime=Regime.UNKNOWN,
        m15_condition="NONE",
        final_bias=Bias.NO_TRADE,
        confidence_score=0,
        bot_v9_permission=BotV9Permission.NO_TRADE,
        manual_plan=manual,
        risk_mode=RiskMode.BLOCKED,
        dca_permission=DCAPermission.BLOCKED,
        no_trade_if=[ReasonCode.RISK_ENGINE_BLOCKED],
        final_decision=FinalDecision.NO_TRADE
    )
    
    report = MarketResearchReport(
        timestamp="2026-05-09T10:00:00Z",
        session="NEW_YORK",
        macro_context=macro,
        decisions=[dec]
    )
    
    html_str = TelegramFormatter.format_report(report)
    
    # Assert Risk is blocked
    assert "<b>Risk:</b> 🛑 <b>BLOCKED</b>" in html_str
    
    # Assert Permission and Decision are blocked
    assert "Permission: 🛑 <b>NO_TRADE</b>" in html_str
    assert "Decision: 🛑 <b>NO_TRADE</b>" in html_str
    
    # Assert reasons highlight
    assert "- 🛑 <b>RISK_ENGINE_BLOCKED</b>" in html_str

def test_telegram_formatter_with_news_context():
    macro = MacroContext(
        macro_regime="TRENDING",
        dxy_bias=Bias.BUY,
        us10y_bias=Bias.BUY,
        gold_macro_bias=Bias.SELL,
        forex_macro_bias=Bias.BUY,
        btc_macro_bias=Bias.SELL,
        risk_level=RiskMode.REDUCED_SIZE,
        summary="Trending but high news"
    )
    
    dec = SymbolResearchDecision(
        symbol="XAUUSD",
        macro_bias=Bias.SELL,
        w1_bias=Bias.SELL,
        d1_bias=Bias.SELL,
        h1_regime=Regime.TREND_MODE,
        m15_condition="PULLBACK",
        final_bias=Bias.SELL,
        confidence_score=90,
        bot_v9_permission=BotV9Permission.ALLOW_SELL_ONLY,
        manual_plan=ManualTradingPlan(bias=Bias.SELL, dca_permission=DCAPermission.MAX_1_LAYER, do_not_trade_if=[]),
        risk_mode=RiskMode.NORMAL,
        dca_permission=DCAPermission.MAX_1_LAYER,
        no_trade_if=[],
        final_decision=FinalDecision.TRADE_ALLOWED
    )
    
    report = MarketResearchReport(
        timestamp="2026-05-09T10:00:00Z",
        session="LONDON",
        macro_context=macro,
        decisions=[dec]
    )
    
    news_ctx = AggregatedNewsContext(
        top_headlines=["US CPI jumps 5%", "War escalation", "Oil spike"],
        detected_topics=[NewsTopic.CPI, NewsTopic.WAR, NewsTopic.OIL],
        affected_assets=["XAUUSD", "EURUSD", "USDJPY"],
        high_impact_count=2,
        medium_impact_count=1,
        low_impact_count=0,
        overall_news_risk=RiskMode.REDUCED_SIZE,
        macro_impact_summary="2 High impact news found",
        bot_v9_advisory="REDUCE_SIZE",
        reason_codes=[ReasonCode.HIGH_IMPACT_NEWS_SOON]
    )
    
    html_str = TelegramFormatter.format_report(report, news_context=news_ctx)
    
    assert "<b>📰 MACRO NEWS CONTEXT</b>" in html_str
    assert "• US CPI jumps 5%" in html_str
    assert "<b>Topics:</b> CPI, WAR, OIL" in html_str
    assert "<b>News Risk:</b> 🛡️ <b>REDUCED_SIZE</b>" in html_str

def test_telegram_formatter_with_ai_advisory(base_report):
    ai = AIAdvisoryOutput(
        ai_macro_summary="AI Summary Test",
        usd_bias=Sentiment.BULLISH,
        gold_bias=Sentiment.BEARISH,
        btc_bias=Sentiment.CAUTION,
        risk_sentiment=RiskSentiment.RISK_OFF,
        affected_assets=["XAUUSD"],
        bot_v9_advisory="WAIT_CONFIRMATION",
        manual_trading_advisory="Manual Test",
        confidence_score=95,
        is_low_confidence=False,
        source="AI_UNIT_TEST"
    )
    
    html_str = TelegramFormatter.format_report(base_report, ai_advisory=ai)
    
    assert "<b>🧠 AI MACRO ADVISORY</b>" in html_str
    assert "<b>Summary:</b> AI Summary Test" in html_str
    assert "<b>USD Bias:</b> BULLISH" in html_str
    assert "<b>Confidence:</b> 95%" in html_str
    assert "<i>Source: AI_UNIT_TEST</i>" in html_str

def test_telegram_formatter_low_confidence(base_report):
    ai = AIAdvisoryOutput(
        ai_macro_summary="Low confidence test",
        usd_bias=Sentiment.NEUTRAL,
        gold_bias=Sentiment.NEUTRAL,
        btc_bias=Sentiment.NEUTRAL,
        risk_sentiment=RiskSentiment.MIXED,
        affected_assets=[],
        bot_v9_advisory="Normal",
        manual_trading_advisory="None",
        confidence_score=50,
        is_low_confidence=True,
        source="AI_UNIT_TEST"
    )
    
    html_str = TelegramFormatter.format_report(base_report, ai_advisory=ai)
    
    assert "⚠️ <b>LOW CONFIDENCE WARNING</b>" in html_str
    assert "<b>Confidence:</b> 50%" in html_str
