import os
from typing import Optional, List
from pydantic import ValidationError
from src.research_market.ai.ai_advisory_schema import AIAdvisoryOutput, Sentiment, RiskSentiment
from src.research_market.macro.macro_advisory_builder import MacroAdvisoryContext
from src.research_market.schemas import RiskMode, ReasonCode, FinalDecision

class AIMacroAnalyst:
    """
    AI Layer for enhanced macro and news interpretation.
    Advisory only. Strictly read-only and safety-first.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("MACRO_AI_API_KEY")

    def analyze(self, macro_ctx: MacroAdvisoryContext) -> AIAdvisoryOutput:
        """
        Main entry point for AI macro analysis.
        In a real scenario, this would call an LLM (OpenAI/Anthropic/Gemini).
        For this design, we provide the infrastructure and safety checks.
        """
        # Safety check: No execution modules or mutation allowed here.
        
        # 1. Prepare prompt (omitted for brevity in this design phase)
        # 2. Call AI API (would be mocked in tests)
        # 3. Parse and validate output
        
        # This is a placeholder for the actual AI call result
        # In tests, this method or the underlying API call will be mocked.
        raise NotImplementedError("AI API call must be mocked in tests or implemented with real keys.")

    def resolve_advisory(self, ai_output: AIAdvisoryOutput, rule_based_ctx: MacroAdvisoryContext) -> AIAdvisoryOutput:
        """
        Enforces safety rules by comparing AI output with rule-based risk context.
        Stricter risk state always wins.
        """
        resolved = ai_output.model_copy()

        # Rule: If AI confidence < 70, we treat it as highly speculative
        if resolved.confidence_score < 70:
            resolved.is_low_confidence = True
            resolved.bot_v9_advisory = f"AI LOW CONFIDENCE ({resolved.confidence_score}%). FOLLOW RULE-BASED ADVISORY: {rule_based_ctx.bot_v9_advisory}"
            # In a real integration, the system would ignore AI-suggested bias upgrades here.

        # Rule: If rule-based state is NO_TRADE (BLOCKED), AI cannot override it.
        if rule_based_ctx.macro_risk_level == RiskMode.BLOCKED:
            resolved.bot_v9_advisory = "NO_TRADE_BEFORE_EVENT (Calendar Priority)"
            resolved.reason_codes = list(set(resolved.reason_codes + rule_based_ctx.combined_reason_codes))
            
        # Rule: Stricter Risk wins
        if rule_based_ctx.macro_risk_level == RiskMode.REDUCED_SIZE and resolved.bot_v9_advisory == "TRADE_ALLOWED":
            resolved.bot_v9_advisory = "REDUCED_SIZE (Rule-based Risk Priority)"
            
        return resolved

    def get_fallback_advisory(self, rule_based_ctx: MacroAdvisoryContext, error_msg: str) -> AIAdvisoryOutput:
        """
        Provides a safe fallback if the AI layer fails or returns invalid data.
        """
        return AIAdvisoryOutput(
            ai_macro_summary=f"AI Analysis failed: {error_msg}. Falling back to rule-based analysis.",
            usd_bias=Sentiment.NEUTRAL,
            gold_bias=Sentiment.NEUTRAL,
            btc_bias=Sentiment.NEUTRAL,
            risk_sentiment=RiskSentiment.MIXED,
            affected_assets=rule_based_ctx.affected_assets,
            bot_v9_advisory=rule_based_ctx.bot_v9_advisory,
            manual_trading_advisory="Follow standard V9 risk protocols.",
            confidence_score=0,
            reason_codes=rule_based_ctx.combined_reason_codes
        )
