from __future__ import annotations
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from src.research_market.schemas import RiskMode, ReasonCode, Bias

class Sentiment(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"
    CAUTION = "CAUTION"

class RiskSentiment(str, Enum):
    RISK_ON = "RISK_ON"
    RISK_OFF = "RISK_OFF"
    MIXED = "MIXED"

class AIAdvisoryOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ai_macro_summary: str = Field(min_length=1)
    usd_bias: Sentiment
    gold_bias: Sentiment
    btc_bias: Sentiment
    risk_sentiment: RiskSentiment
    affected_assets: List[str]
    bot_v9_advisory: str
    manual_trading_advisory: str
    confidence_score: int = Field(ge=0, le=100)
    is_low_confidence: bool = False
    source: str = "AI_ANALYST_V1"
    reason_codes: List[ReasonCode] = Field(default_factory=list)
