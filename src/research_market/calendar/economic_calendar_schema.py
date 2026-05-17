from __future__ import annotations
from enum import Enum
from typing import List, Optional, Any
from pydantic import BaseModel, ConfigDict, Field
from src.research_market.schemas import RiskMode, ReasonCode

class EventImpact(str, Enum):
    HIGH_IMPACT = "HIGH_IMPACT"
    MEDIUM_IMPACT = "MEDIUM_IMPACT"
    LOW_IMPACT = "LOW_IMPACT"

class EconomicEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_name: str = Field(min_length=1)
    currency: str
    timestamp: str  # ISO 8601 format
    impact: EventImpact
    forecast: Optional[str] = None
    previous: Optional[str] = None
    actual: Optional[str] = None
    source: str

class EconomicCalendarContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    upcoming_events: List[EconomicEvent]
    high_impact_events: List[EconomicEvent]
    affected_assets: List[str]
    time_to_event_minutes: Optional[int] = None
    event_risk_level: RiskMode
    bot_v9_advisory: str
    reason_codes: List[ReasonCode]
