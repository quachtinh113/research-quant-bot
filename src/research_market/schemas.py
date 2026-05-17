from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Bias(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    BUY_PULLBACK = "BUY_PULLBACK"
    SELL_RALLY = "SELL_RALLY"
    SELL_RETEST_ONLY = "SELL_RETEST_ONLY"
    NEUTRAL = "NEUTRAL"
    CONFLICT = "CONFLICT"
    CAUTION = "CAUTION"
    NO_TRADE = "NO_TRADE"
    WAIT_CONFIRMATION = "WAIT_CONFIRMATION"


class BotV9Permission(str, Enum):
    ALLOW_BUY_ONLY = "ALLOW_BUY_ONLY"
    ALLOW_SELL_ONLY = "ALLOW_SELL_ONLY"
    ALLOW_BOTH_SMALL_SIZE = "ALLOW_BOTH_SMALL_SIZE"
    WAIT_CONFIRMATION = "WAIT_CONFIRMATION"
    REDUCE_SIZE = "REDUCE_SIZE"
    NO_TRADE = "NO_TRADE"


class FinalDecision(str, Enum):
    TRADE_ALLOWED = "TRADE_ALLOWED"
    WAIT_CONFIRMATION = "WAIT_CONFIRMATION"
    REDUCE_SIZE = "REDUCE_SIZE"
    NO_TRADE = "NO_TRADE"


class Regime(str, Enum):
    TREND_MODE = "TREND_MODE"
    TRANSITION_MODE = "TRANSITION_MODE"
    RANGE_MODE = "RANGE_MODE"
    RANGE_OR_NO_TRADE = "RANGE_OR_NO_TRADE"
    VOLATILITY_SPIKE = "VOLATILITY_SPIKE"
    UNKNOWN = "UNKNOWN"


class RiskMode(str, Enum):
    NORMAL = "NORMAL"
    REDUCED_SIZE = "REDUCED_SIZE"
    HIGH_RISK = "HIGH_RISK"
    BLOCKED = "BLOCKED"


class DCAPermission(str, Enum):
    NONE = "NONE"
    MAX_1_LAYER = "MAX_1_LAYER"
    MAX_2_LAYERS = "MAX_2_LAYERS"
    MAX_3_LAYERS = "MAX_3_LAYERS"
    BLOCKED = "BLOCKED"


class ReasonCode(str, Enum):
    W1_D1_CONFLICT = "W1_D1_CONFLICT"
    HIGH_IMPACT_NEWS_SOON = "HIGH_IMPACT_NEWS_SOON"
    ADX_WEAK = "ADX_WEAK"
    RSI_NOISY_ZONE = "RSI_NOISY_ZONE"
    ATR_SPIKE = "ATR_SPIKE"
    SPREAD_ABNORMAL = "SPREAD_ABNORMAL"
    PRICE_IN_MIDDLE_OF_RANGE = "PRICE_IN_MIDDLE_OF_RANGE"
    SUPPORT_BROKEN = "SUPPORT_BROKEN"
    RESISTANCE_REJECTED = "RESISTANCE_REJECTED"
    DATA_MISSING = "DATA_MISSING"
    RISK_ENGINE_BLOCKED = "RISK_ENGINE_BLOCKED"
    WAITING_FOR_CONFIRMATION = "WAITING_FOR_CONFIRMATION"


class MacroContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    macro_regime: str
    dxy_bias: Bias
    us10y_bias: Bias
    gold_macro_bias: Bias
    forex_macro_bias: Bias
    btc_macro_bias: Bias
    risk_level: RiskMode
    high_impact_news: bool = False
    summary: str = Field(min_length=1)


class TimeframeBias(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timeframe: str
    bias: Bias
    rsi_14: Optional[float] = Field(default=None, ge=0, le=100)
    rsi_5: Optional[float] = Field(default=None, ge=0, le=100)
    adx_14: Optional[float] = Field(default=None, ge=0)
    atr_14: Optional[float] = Field(default=None, ge=0)
    structure: Optional[str] = None
    key_support: Optional[str] = None
    key_resistance: Optional[str] = None
    note: Optional[str] = None

    @field_validator("timeframe")
    @classmethod
    def validate_timeframe(cls, value: str) -> str:
        allowed = {"W1", "D1", "H4", "H1", "M15", "M5", "M3"}
        if value not in allowed:
            raise ValueError(f"timeframe must be one of {sorted(allowed)}")
        return value


class RegimeSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")

    regime: Regime
    adx: Optional[float] = Field(default=None, ge=0)
    rsi: Optional[float] = Field(default=None, ge=0, le=100)
    atr_state: str
    trade_mode: str
    risk_adjustment: RiskMode


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    bias: Bias
    conditions: list[str] = Field(default_factory=list)
    confidence: int = Field(ge=0, le=100)

    @field_validator("conditions")
    @classmethod
    def validate_conditions(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("scenario must include at least one condition")
        return value


class ManualTradingPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bias: Bias
    entry_zone: Optional[str] = None
    invalid_zone: Optional[str] = None
    entry_trigger: Optional[str] = None
    stop_loss_logic: Optional[str] = None
    take_profit_logic: Optional[str] = None
    dca_permission: DCAPermission
    do_not_trade_if: list[ReasonCode] = Field(default_factory=list)


class RiskAdvisory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    daily_loss_status: str
    drawdown_status: str
    correlation_status: str
    news_status: str
    spread_status: str
    dca_status: DCAPermission
    final_risk_decision: FinalDecision
    risk_veto: bool = False
    reason_codes: list[ReasonCode] = Field(default_factory=list)


class SymbolResearchDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    symbol: str = Field(min_length=1)
    macro_bias: Bias
    w1_bias: Bias
    d1_bias: Bias
    h1_regime: Regime
    m15_condition: str
    final_bias: Bias
    confidence_score: int = Field(ge=0, le=100)
    bot_v9_permission: BotV9Permission
    manual_plan: ManualTradingPlan
    risk_mode: RiskMode
    dca_permission: DCAPermission
    invalid_if: Optional[str] = None
    no_trade_if: list[ReasonCode] = Field(default_factory=list)
    final_decision: FinalDecision

    @field_validator("symbol")
    @classmethod
    def normalize_symbol(cls, value: str) -> str:
        return value.upper().strip()

    @field_validator("no_trade_if")
    @classmethod
    def require_reason_for_no_trade(cls, value: list[ReasonCode], info):
        return value


class MarketResearchReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timestamp: str
    session: str
    macro_context: MacroContext
    decisions: list[SymbolResearchDecision] = Field(min_length=1)

    @field_validator("session")
    @classmethod
    def validate_session(cls, value: str) -> str:
        allowed = {"ASIA", "LONDON", "NEW_YORK", "DAILY", "WEEKLY"}
        if value not in allowed:
            raise ValueError(f"session must be one of {sorted(allowed)}")
        return value
