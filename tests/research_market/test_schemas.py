import pytest
from pydantic import ValidationError

from src.research_market.schemas import (
    Bias,
    BotV9Permission,
    DCAPermission,
    FinalDecision,
    MacroContext,
    ManualTradingPlan,
    MarketResearchReport,
    ReasonCode,
    Regime,
    RiskMode,
    SymbolResearchDecision,
)


def make_valid_decision() -> SymbolResearchDecision:
    manual_plan = ManualTradingPlan(
        bias=Bias.BUY_PULLBACK,
        entry_zone="Support zone",
        invalid_zone="Break below support",
        entry_trigger="M15 bullish confirmation",
        stop_loss_logic="Below pullback low",
        take_profit_logic="Nearest resistance",
        dca_permission=DCAPermission.MAX_2_LAYERS,
        do_not_trade_if=[
            ReasonCode.HIGH_IMPACT_NEWS_SOON,
            ReasonCode.RSI_NOISY_ZONE,
        ],
    )

    return SymbolResearchDecision(
        symbol="xauusd",
        macro_bias=Bias.BUY,
        w1_bias=Bias.BUY,
        d1_bias=Bias.BUY_PULLBACK,
        h1_regime=Regime.TREND_MODE,
        m15_condition="WAIT_PULLBACK",
        final_bias=Bias.BUY_PULLBACK,
        confidence_score=78,
        bot_v9_permission=BotV9Permission.ALLOW_BUY_ONLY,
        manual_plan=manual_plan,
        risk_mode=RiskMode.REDUCED_SIZE,
        dca_permission=DCAPermission.MAX_2_LAYERS,
        invalid_if="H1 support breaks",
        no_trade_if=[
            ReasonCode.HIGH_IMPACT_NEWS_SOON,
            ReasonCode.SPREAD_ABNORMAL,
        ],
        final_decision=FinalDecision.WAIT_CONFIRMATION,
    )


def test_symbol_is_normalized_to_uppercase():
    decision = make_valid_decision()

    assert decision.symbol == "XAUUSD"


def test_confidence_score_must_be_between_0_and_100():
    with pytest.raises(ValidationError):
        data = make_valid_decision().model_dump()
        data["confidence_score"] = 101
        SymbolResearchDecision(**data)

    with pytest.raises(ValidationError):
        data = make_valid_decision().model_dump()
        data["confidence_score"] = -1
        SymbolResearchDecision(**data)


def test_invalid_enum_value_is_rejected():
    with pytest.raises(ValidationError):
        data = make_valid_decision().model_dump()
        data["bot_v9_permission"] = "ALL_IN_BUY"
        SymbolResearchDecision(**data)


def test_extra_fields_are_forbidden():
    with pytest.raises(ValidationError):
        data = make_valid_decision().model_dump()
        data["unexpected_field"] = "not_allowed"
        SymbolResearchDecision(**data)


def test_market_research_report_validates_successfully():
    macro_context = MacroContext(
        macro_regime="USD_WEAK_RISK_OFF",
        dxy_bias=Bias.SELL,
        us10y_bias=Bias.NEUTRAL,
        gold_macro_bias=Bias.BUY,
        forex_macro_bias=Bias.SELL,
        btc_macro_bias=Bias.CAUTION,
        risk_level=RiskMode.HIGH_RISK,
        high_impact_news=True,
        summary="USD weak, gold supported, BTC caution.",
    )

    report = MarketResearchReport(
        timestamp="2026-05-09T09:00:00+07:00",
        session="DAILY",
        macro_context=macro_context,
        decisions=[make_valid_decision()],
    )

    assert report.session == "DAILY"
    assert report.decisions[0].symbol == "XAUUSD"


def test_invalid_session_is_rejected():
    macro_context = MacroContext(
        macro_regime="USD_WEAK_RISK_OFF",
        dxy_bias=Bias.SELL,
        us10y_bias=Bias.NEUTRAL,
        gold_macro_bias=Bias.BUY,
        forex_macro_bias=Bias.SELL,
        btc_macro_bias=Bias.CAUTION,
        risk_level=RiskMode.HIGH_RISK,
        high_impact_news=True,
        summary="Valid macro context.",
    )

    with pytest.raises(ValidationError):
        MarketResearchReport(
            timestamp="2026-05-09T09:00:00+07:00",
            session="RANDOM_SESSION",
            macro_context=macro_context,
            decisions=[make_valid_decision()],
        )
