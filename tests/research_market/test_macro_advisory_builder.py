import pytest
from src.research_market.news.news_context_builder import AggregatedNewsContext
from src.research_market.news.news_schema import NewsTopic, NewsImpact
from src.research_market.calendar.economic_calendar_schema import EconomicCalendarContext, EconomicEvent, EventImpact
from src.research_market.macro.macro_advisory_builder import MacroAdvisoryBuilder, MacroAdvisoryContext
from src.research_market.schemas import RiskMode, ReasonCode, FinalDecision

@pytest.fixture
def builder():
    return MacroAdvisoryBuilder()

@pytest.fixture
def sample_news_ctx():
    return AggregatedNewsContext(
        top_headlines=["US CPI jumps to 5%", "War escalation"],
        detected_topics=[NewsTopic.CPI, NewsTopic.WAR],
        affected_assets=["XAUUSD", "EURUSD"],
        high_impact_count=2,
        medium_impact_count=0,
        low_impact_count=0,
        overall_news_risk=RiskMode.REDUCED_SIZE,
        macro_impact_summary="2 High impact news found",
        bot_v9_advisory="REDUCE_SIZE",
        reason_codes=[ReasonCode.HIGH_IMPACT_NEWS_SOON]
    )

@pytest.fixture
def sample_calendar_ctx():
    event = EconomicEvent(
        event_name="FOMC",
        currency="USD",
        timestamp="2026-05-10T12:00:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    return EconomicCalendarContext(
        upcoming_events=[event],
        high_impact_events=[event],
        affected_assets=["XAUUSD", "USDJPY"],
        time_to_event_minutes=45,
        event_risk_level=RiskMode.REDUCED_SIZE,
        bot_v9_advisory="WAIT_CONFIRMATION_OR_NO_TRADE",
        reason_codes=[ReasonCode.HIGH_IMPACT_NEWS_SOON]
    )

def test_builder_combines_contexts(builder, sample_news_ctx, sample_calendar_ctx):
    context = builder.build(sample_news_ctx, sample_calendar_ctx)
    
    assert context.macro_risk_level == RiskMode.REDUCED_SIZE
    assert "XAUUSD" in context.affected_assets
    assert "EURUSD" in context.affected_assets
    assert "USDJPY" in context.affected_assets
    # Deduplication check
    assert len([a for a in context.affected_assets if a == "XAUUSD"]) == 1
    
    assert len(context.top_news_headlines) == 2
    assert len(context.upcoming_high_impact_events) == 1
    assert ReasonCode.HIGH_IMPACT_NEWS_SOON in context.combined_reason_codes

def test_calendar_no_trade_override(builder, sample_news_ctx, sample_calendar_ctx):
    sample_calendar_ctx.bot_v9_advisory = "NO_TRADE_BEFORE_EVENT"
    
    context = builder.build(sample_news_ctx, sample_calendar_ctx)
    
    assert context.final_macro_state == FinalDecision.NO_TRADE
    assert context.macro_risk_level == RiskMode.BLOCKED
    assert context.bot_v9_advisory == "NO_TRADE_BEFORE_EVENT"

def test_dual_reduced_size(builder, sample_news_ctx, sample_calendar_ctx):
    context = builder.build(sample_news_ctx, sample_calendar_ctx)
    
    assert context.final_macro_state == FinalDecision.REDUCE_SIZE
    assert "WAIT_CONFIRMATION_OR_REDUCE_SIZE" in context.bot_v9_advisory

def test_deterministic_output(builder, sample_news_ctx, sample_calendar_ctx):
    ctx1 = builder.build(sample_news_ctx, sample_calendar_ctx)
    ctx2 = builder.build(sample_news_ctx, sample_calendar_ctx)
    
    assert ctx1.model_dump() == ctx2.model_dump()

def test_no_execution_signals(builder, sample_news_ctx, sample_calendar_ctx):
    context = builder.build(sample_news_ctx, sample_calendar_ctx)
    advisory_upper = context.bot_v9_advisory.upper()
    assert "BUY" not in advisory_upper
    assert "SELL" not in advisory_upper

def test_normal_conditions(builder):
    news = AggregatedNewsContext(
        top_headlines=[], detected_topics=[], affected_assets=[],
        high_impact_count=0, medium_impact_count=0, low_impact_count=0,
        overall_news_risk=RiskMode.NORMAL, macro_impact_summary="None",
        bot_v9_advisory="Normal", reason_codes=[]
    )
    cal = EconomicCalendarContext(
        upcoming_events=[], high_impact_events=[], affected_assets=[],
        time_to_event_minutes=None, event_risk_level=RiskMode.NORMAL,
        bot_v9_advisory="Clear", reason_codes=[]
    )
    
    context = builder.build(news, cal)
    assert context.final_macro_state == FinalDecision.TRADE_ALLOWED
    assert context.macro_risk_level == RiskMode.NORMAL
