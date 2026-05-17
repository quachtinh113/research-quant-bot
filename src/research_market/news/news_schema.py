from __future__ import annotations
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from src.research_market.schemas import RiskMode, ReasonCode

class NewsImpact(str, Enum):
    HIGH_IMPACT = "HIGH_IMPACT"
    MEDIUM_IMPACT = "MEDIUM_IMPACT"
    LOW_IMPACT = "LOW_IMPACT"

class NewsTopic(str, Enum):
    CPI = "CPI"
    PPI = "PPI"
    NFP = "NFP"
    FED = "FED"
    FOMC = "FOMC"
    DXY = "DXY"
    US10Y = "US10Y"
    GOLD = "GOLD"
    OIL = "OIL"
    HORMUZ = "HORMUZ"
    WAR = "WAR"
    BTC = "BTC"
    CRYPTO_REGULATION = "CRYPTO_REGULATION"
    JPY_SAFE_HAVEN = "JPY_SAFE_HAVEN"
    CFTC_POSITIONING = "CFTC_POSITIONING"
    GEOPOLITICAL_RISK = "GEOPOLITICAL_RISK"
    CRYPTO = "CRYPTO"

class NewsHeadline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    headline: str = Field(min_length=1)
    timestamp: str
    source: str
    category: str

class NewsContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    headline: str
    topics: List[NewsTopic] = Field(default_factory=list)
    macro_impact: NewsImpact
    affected_assets: List[str] = Field(default_factory=list)
    risk_level: RiskMode
    bot_v9_advisory: str
    reason_codes: List[ReasonCode] = Field(default_factory=list)
