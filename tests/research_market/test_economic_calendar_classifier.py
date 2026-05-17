import pytest
from src.research_market.calendar.economic_calendar_schema import EconomicEvent, EventImpact
from src.research_market.calendar.economic_calendar_classifier import EconomicCalendarClassifier
from src.research_market.schemas import RiskMode, ReasonCode

@pytest.fixture
def classifier():
    return EconomicCalendarClassifier()

def test_cpi_impact_classification(classifier):
    event = EconomicEvent(
        event_name="CPI y/y",
        currency="USD",
        timestamp="2026-05-10T12:30:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    # 2 hours before
    context = classifier.classify([event], "2026-05-10T10:30:00Z")
    assert context.high_impact_events[0].event_name == "CPI y/y"
    assert "EURUSD" in context.affected_assets

def test_fomc_impact_classification(classifier):
    event = EconomicEvent(
        event_name="FOMC Statement",
        currency="USD",
        timestamp="2026-05-10T18:00:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    context = classifier.classify([event], "2026-05-10T16:00:00Z")
    assert event.impact == EventImpact.HIGH_IMPACT
    assert "XAUUSD" in context.affected_assets

def test_boj_mapping(classifier):
    event = EconomicEvent(
        event_name="BOJ Policy Rate",
        currency="JPY",
        timestamp="2026-05-10T03:00:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    context = classifier.classify([event], "2026-05-10T01:00:00Z")
    assert "USDJPY" in context.affected_assets
    assert "EURUSD" not in context.affected_assets

def test_ecb_mapping(classifier):
    event = EconomicEvent(
        event_name="ECB Press Conference",
        currency="EUR",
        timestamp="2026-05-10T13:45:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    context = classifier.classify([event], "2026-05-10T11:45:00Z")
    assert "EURUSD" in context.affected_assets

def test_boe_mapping(classifier):
    event = EconomicEvent(
        event_name="BOE Monetary Policy Report",
        currency="GBP",
        timestamp="2026-05-10T12:00:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    context = classifier.classify([event], "2026-05-10T10:00:00Z")
    assert "GBPUSD" in context.affected_assets

def test_risk_trigger_within_60m(classifier):
    event = EconomicEvent(
        event_name="Core Retail Sales m/m",
        currency="USD",
        timestamp="2026-05-10T12:30:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    # 45 minutes before
    context = classifier.classify([event], "2026-05-10T11:45:00Z")
    assert context.event_risk_level == RiskMode.REDUCED_SIZE
    assert ReasonCode.HIGH_IMPACT_NEWS_SOON in context.reason_codes
    assert "WAIT_CONFIRMATION_OR_NO_TRADE" in context.bot_v9_advisory

def test_risk_trigger_cpi_within_30m(classifier):
    event = EconomicEvent(
        event_name="CPI m/m",
        currency="USD",
        timestamp="2026-05-10T12:30:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    # 20 minutes before
    context = classifier.classify([event], "2026-05-10T12:10:00Z")
    assert "NO_TRADE_BEFORE_EVENT" in context.bot_v9_advisory

def test_deterministic_output(classifier):
    event = EconomicEvent(
        event_name="NFP",
        currency="USD",
        timestamp="2026-05-10T12:30:00Z",
        impact=EventImpact.HIGH_IMPACT,
        source="FXStreet"
    )
    ctx1 = classifier.classify([event], "2026-05-10T12:10:00Z")
    ctx2 = classifier.classify([event], "2026-05-10T12:10:00Z")
    assert ctx1.model_dump() == ctx2.model_dump()

def test_normal_risk_no_event_near(classifier):
    event = EconomicEvent(
        event_name="Unimportant Data",
        currency="USD",
        timestamp="2026-05-10T18:00:00Z",
        impact=EventImpact.LOW_IMPACT,
        source="FXStreet"
    )
    # 4 hours before
    context = classifier.classify([event], "2026-05-10T14:00:00Z")
    assert context.event_risk_level == RiskMode.NORMAL
    assert context.time_to_event_minutes is None # Out of 2h window in my logic
