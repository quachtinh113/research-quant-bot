import json
from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from src.research_market.schemas import MarketResearchReport, MacroContext, SymbolResearchDecision
from src.research_market.news.news_schema import NewsHeadline
from src.research_market.news.news_context_builder import NewsContextBuilder
from src.research_market.calendar.economic_calendar_schema import EconomicEvent
from src.research_market.calendar.economic_calendar_classifier import EconomicCalendarClassifier
from src.research_market.macro.macro_advisory_builder import MacroAdvisoryBuilder, MacroAdvisoryContext
from src.research_market.ai.ai_macro_analyst import AIMacroAnalyst
from src.research_market.ai.ai_advisory_schema import AIAdvisoryOutput

class MacroEnhancedMarketResearchReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timestamp: str
    session: str
    macro_context: MacroContext
    macro_advisory_context: MacroAdvisoryContext
    ai_macro_advisory: Optional[AIAdvisoryOutput] = None
    decisions: List[SymbolResearchDecision]

class MacroEnhancedReportGenerator:
    """
    Generates a MarketResearchReport enriched with news, economic calendar, and optional AI analysis.
    """

    def __init__(self):
        self.news_builder = NewsContextBuilder()
        self.calendar_classifier = EconomicCalendarClassifier()
        self.macro_builder = MacroAdvisoryBuilder()
        self.ai_analyst = AIMacroAnalyst()

    def generate(
        self, 
        base_report: MarketResearchReport, 
        news_headlines: List[NewsHeadline], 
        calendar_events: List[EconomicEvent],
        enable_ai: bool = False
    ) -> MacroEnhancedMarketResearchReport:
        
        # 1. Build News Context
        news_ctx = self.news_builder.build(news_headlines)
        
        # 2. Build Calendar Context
        calendar_ctx = self.calendar_classifier.classify(calendar_events, base_report.timestamp)
        
        # 3. Build Integrated Macro Advisory (Rule-based)
        macro_ctx = self.macro_builder.build(news_ctx, calendar_ctx)
        
        # 4. Optional AI Enrichment
        ai_advisory = None
        if enable_ai:
            try:
                raw_ai_output = self.ai_analyst.analyze(macro_ctx)
                ai_advisory = self.ai_analyst.resolve_advisory(raw_ai_output, macro_ctx)
            except Exception as e:
                # Fallback to rule-based if AI fails
                ai_advisory = self.ai_analyst.get_fallback_advisory(macro_ctx, str(e))
        
        # 5. Construct Enhanced Report
        return MacroEnhancedMarketResearchReport(
            timestamp=base_report.timestamp,
            session=base_report.session,
            macro_context=base_report.macro_context,
            macro_advisory_context=macro_ctx,
            ai_macro_advisory=ai_advisory,
            decisions=base_report.decisions
        )
