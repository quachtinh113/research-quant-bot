from typing import List, Set, Optional
from pydantic import BaseModel, ConfigDict
from src.research_market.news.news_schema import NewsTopic
from src.research_market.news.news_context_builder import AggregatedNewsContext
from src.research_market.calendar.economic_calendar_schema import EconomicCalendarContext, EconomicEvent
from src.research_market.schemas import RiskMode, ReasonCode, FinalDecision

class MacroAdvisoryContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    macro_risk_level: RiskMode
    macro_summary: str
    news_risk: RiskMode
    calendar_risk: RiskMode
    combined_reason_codes: List[ReasonCode]
    affected_assets: List[str]
    top_news_headlines: List[str]
    detected_topics: List[NewsTopic]
    upcoming_high_impact_events: List[EconomicEvent]
    bot_v9_advisory: str
    manual_trading_advisory: str
    final_macro_state: FinalDecision

class MacroAdvisoryBuilder:
    """
    Integrates News and Economic Calendar contexts into a single advisory state.
    """

    def build(self, news_ctx: AggregatedNewsContext, calendar_ctx: EconomicCalendarContext) -> MacroAdvisoryContext:
        # Aggregations
        combined_reason_codes: Set[ReasonCode] = set(news_ctx.reason_codes)
        combined_reason_codes.update(calendar_ctx.reason_codes)
        
        affected_assets: Set[str] = set(news_ctx.affected_assets)
        affected_assets.update(calendar_ctx.affected_assets)
        
        # Risk Determination
        final_macro_state = FinalDecision.TRADE_ALLOWED
        macro_risk_level = RiskMode.NORMAL
        bot_v9_advisory = "Macro conditions are clear for trading."
        manual_trading_advisory = "Standard trading size permitted."

        # Rule 1: Calendar NO_TRADE overrides everything
        if "NO_TRADE_BEFORE_EVENT" in calendar_ctx.bot_v9_advisory:
            final_macro_state = FinalDecision.NO_TRADE
            macro_risk_level = RiskMode.BLOCKED
            bot_v9_advisory = "NO_TRADE_BEFORE_EVENT"
            manual_trading_advisory = "STAY ASIDE. Ultra high-impact event approaching."
        
        # Rule 2: Dual REDUCED_SIZE
        elif news_ctx.overall_news_risk == RiskMode.REDUCED_SIZE and calendar_ctx.event_risk_level == RiskMode.REDUCED_SIZE:
            final_macro_state = FinalDecision.REDUCE_SIZE
            macro_risk_level = RiskMode.REDUCED_SIZE
            bot_v9_advisory = "WAIT_CONFIRMATION_OR_REDUCE_SIZE"
            manual_trading_advisory = "Caution: Both news and calendar suggest volatility. Reduce size."
            
        # Rule 3: Single REDUCED_SIZE
        elif news_ctx.overall_news_risk == RiskMode.REDUCED_SIZE or calendar_ctx.event_risk_level == RiskMode.REDUCED_SIZE:
            final_macro_state = FinalDecision.REDUCE_SIZE
            macro_risk_level = RiskMode.REDUCED_SIZE
            bot_v9_advisory = "REDUCE_SIZE: High-impact macro catalyst detected."
            manual_trading_advisory = "Reduced size recommended due to macro data."

        summary = f"News: {news_ctx.macro_impact_summary} | Calendar: {calendar_ctx.bot_v9_advisory}"

        return MacroAdvisoryContext(
            macro_risk_level=macro_risk_level,
            macro_summary=summary,
            news_risk=news_ctx.overall_news_risk,
            calendar_risk=calendar_ctx.event_risk_level,
            combined_reason_codes=sorted(list(combined_reason_codes)),
            affected_assets=sorted(list(affected_assets)),
            top_news_headlines=news_ctx.top_headlines[:5],
            detected_topics=news_ctx.detected_topics,
            upcoming_high_impact_events=calendar_ctx.high_impact_events,
            bot_v9_advisory=bot_v9_advisory,
            manual_trading_advisory=manual_trading_advisory,
            final_macro_state=final_macro_state
        )
