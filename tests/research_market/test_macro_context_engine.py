import pytest
from research_market.macro_context_engine import MacroContextEngine
from research_market.schemas import MacroContextOutput, MacroRegime, BiasDirection, RiskLevel

def test_evaluate_macro_context_with_data():
    engine = MacroContextEngine()
    
    mock_data = {
        "dxy_trend": "DOWN",
        "fed_tone": "DOVISH",
        "geopolitical_risk": "HIGH"
    }
    
    result = engine.evaluate(mock_data)
    
    assert isinstance(result, MacroContextOutput)
    assert result.macro_regime == MacroRegime.USD_WEAK_RISK_OFF
    assert result.dxy_bias == BiasDirection.BEARISH
    assert result.gold_macro_bias == BiasDirection.BULLISH
    assert result.risk_level == RiskLevel.MEDIUM_HIGH
    assert "MACRO_EVAL_01" in result.reason_code

def test_evaluate_macro_context_empty_data():
    engine = MacroContextEngine()
    
    result = engine.evaluate({})
    
    assert isinstance(result, MacroContextOutput)
    assert result.macro_regime == MacroRegime.MIXED
    assert result.dxy_bias == BiasDirection.NEUTRAL
    assert result.risk_level == RiskLevel.MEDIUM
    assert "MACRO_DEFAULT_01" in result.reason_code
