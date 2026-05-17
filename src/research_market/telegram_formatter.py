from typing import Optional, Any
from src.research_market.schemas import MarketResearchReport, SymbolResearchDecision, RiskMode, FinalDecision
from src.research_market.news.news_context_builder import AggregatedNewsContext
from src.research_market.ai.ai_advisory_schema import AIAdvisoryOutput

class TelegramFormatter:
    """
    Strictly read-only formatter that converts MarketResearchReport into Telegram HTML.
    Includes support for News Context and AI Macro Advisory.
    """

    @staticmethod
    def format_report(
        report: MarketResearchReport, 
        news_context: Optional[AggregatedNewsContext] = None,
        ai_advisory: Optional[AIAdvisoryOutput] = None
    ) -> str:
        lines = []
        
        lines.append("<b>📊 MARKET RESEARCH REPORT</b>")
        lines.append(f"<b>Session:</b> {report.session}")
        
        # Risk Formatting
        risk_level = report.macro_context.risk_level
        risk_str = risk_level.value
        if risk_level == RiskMode.BLOCKED:
            risk_str = f"🛑 <b>{risk_str}</b>"
        elif risk_level == RiskMode.REDUCED_SIZE:
            risk_str = f"🛡️ <b>{risk_str}</b>"
        elif risk_level == RiskMode.HIGH_RISK:
            risk_str = f"⚠️ <b>{risk_str}</b>"
            
        lines.append(f"<b>Risk:</b> {risk_str}")
        lines.append("")
        
        # News Context Section
        if news_context is not None:
            lines.extend(TelegramFormatter._format_news_context(news_context))
            lines.append("")

        # AI Macro Advisory Section
        if ai_advisory is not None:
            lines.extend(TelegramFormatter._format_ai_advisory(ai_advisory))
            lines.append("")

        for decision in report.decisions:
            lines.extend(TelegramFormatter._format_decision(decision))
            
        return "\n".join(lines).strip()

    @staticmethod
    def _format_news_context(ctx: Any) -> list[str]:
        lines = []
        lines.append("<b>📰 MACRO NEWS CONTEXT</b>")
        
        # Support both AggregatedNewsContext and MacroAdvisoryContext
        headlines = getattr(ctx, "top_headlines", getattr(ctx, "top_news_headlines", []))
        
        # Headlines (top 3)
        for h in headlines[:3]:
            lines.append(f"• {h}")
        if len(headlines) > 3:
            lines.append(f"• ... and {len(headlines) - 3} more")
            
        # Calendar Events (top 3)
        events = getattr(ctx, "upcoming_high_impact_events", [])
        for e in events[:3]:
            # e is EconomicEvent object
            lines.append(f"• 📅 {e.currency}: {e.event_name}")
        if len(events) > 3:
            lines.append(f"• ... and {len(events) - 3} more events")
            
        # Topics (AggregatedNewsContext has detected_topics, MacroAdvisoryContext has it embedded in summary or not at all)
        if hasattr(ctx, "detected_topics"):
            lines.append(f"<b>Topics:</b> {', '.join([t.value for t in ctx.detected_topics])}")
        
        lines.append(f"<b>Assets:</b> {', '.join(ctx.affected_assets)}")
        
        # Risk & Advisory
        # AggregatedNewsContext: overall_news_risk, MacroAdvisoryContext: news_risk
        risk = getattr(ctx, "overall_news_risk", getattr(ctx, "news_risk", RiskMode.NORMAL))
        risk_str = risk.value
        if risk == RiskMode.REDUCED_SIZE:
            risk_str = f"🛡️ <b>{risk_str}</b>"
        
        lines.append(f"<b>News Risk:</b> {risk_str}")
        
        # Advisory
        advisory = getattr(ctx, "bot_v9_advisory", "")
        lines.append(f"<b>Advisory:</b> {advisory}")
        
        # Alerts
        # AggregatedNewsContext: reason_codes, MacroAdvisoryContext: combined_reason_codes
        reasons = getattr(ctx, "reason_codes", getattr(ctx, "combined_reason_codes", []))
        if reasons:
            lines.append(f"<b>Alerts:</b> {', '.join([r.value for r in reasons])}")
            
        return lines

    @staticmethod
    def _format_ai_advisory(ai: AIAdvisoryOutput) -> list[str]:
        lines = []
        lines.append("<b>🧠 AI MACRO ADVISORY</b>")
        
        if ai.is_low_confidence:
            lines.append("⚠️ <b>LOW CONFIDENCE WARNING</b>")
            
        lines.append(f"<b>Summary:</b> {ai.ai_macro_summary}")
        lines.append(f"<b>USD Bias:</b> {ai.usd_bias.value}")
        lines.append(f"<b>Gold Bias:</b> {ai.gold_bias.value}")
        lines.append(f"<b>BTC Bias:</b> {ai.btc_bias.value}")
        lines.append(f"<b>Risk Sentiment:</b> {ai.risk_sentiment.value}")
        lines.append(f"<b>Confidence:</b> {ai.confidence_score}%")
        
        if ai.reason_codes:
            lines.append(f"<b>Reasons:</b> {', '.join([r.value for r in ai.reason_codes])}")
            
        lines.append(f"<i>Source: {ai.source}</i>")
        return lines

    @staticmethod
    def _format_decision(decision: SymbolResearchDecision) -> list[str]:
        lines = []
        lines.append(f"<b>{decision.symbol}</b>")
        lines.append(f"Bias: {decision.final_bias.value}")
        
        # Highlight NO_TRADE and REDUCE_SIZE in BotV9Permission
        perm_val = decision.bot_v9_permission.value
        if "NO_TRADE" in perm_val:
            perm_val = f"🛑 <b>{perm_val}</b>"
        elif "REDUCE_SIZE" in perm_val:
            perm_val = f"🛡️ <b>{perm_val}</b>"
            
        lines.append(f"Permission: {perm_val}")
        
        # Highlight NO_TRADE and REDUCE_SIZE in FinalDecision
        dec_val = decision.final_decision.value
        if dec_val == FinalDecision.NO_TRADE.value:
            dec_val = f"🛑 <b>{dec_val}</b>"
        elif dec_val == FinalDecision.REDUCE_SIZE.value:
            dec_val = f"🛡️ <b>{dec_val}</b>"
            
        lines.append(f"Decision: {dec_val}")
        
        # Format Reasons
        if decision.no_trade_if:
            lines.append("Reasons:")
            for reason in decision.no_trade_if:
                # Highlight RISK_ENGINE_BLOCKED explicitly
                if reason.value == "RISK_ENGINE_BLOCKED":
                    lines.append(f"- 🛑 <b>{reason.value}</b>")
                else:
                    lines.append(f"- {reason.value}")
                    
        lines.append("")
        return lines
