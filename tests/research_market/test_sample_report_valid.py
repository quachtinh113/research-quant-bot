import pytest
from pathlib import Path

from src.research_market.dashboard.report_loader import load_market_research_report
from src.research_market.schemas import MarketResearchReport, FinalDecision, BotV9Permission, ReasonCode

def test_sample_report_loads_and_preserves_rules():
    project_root = Path(__file__).parent.parent.parent
    sample_path = project_root / "sample_reports" / "valid_market_research_report.json"
    
    # 1. Assert the sample returns a MarketResearchReport object
    report = load_market_research_report(sample_path)
    assert isinstance(report, MarketResearchReport)
    
    symbols = [dec.symbol for dec in report.decisions]
    assert "XAUUSD" in symbols
    assert "EURUSD" in symbols
    assert "USDJPY" in symbols
    assert "BTCUSD" in symbols
    
    # 2. Assert at least one decision contains NO_TRADE or REDUCE_SIZE
    has_no_trade_or_reduce_size = False
    for dec in report.decisions:
        if dec.final_decision in (FinalDecision.NO_TRADE, FinalDecision.REDUCE_SIZE) or \
           dec.bot_v9_permission in (BotV9Permission.NO_TRADE, BotV9Permission.REDUCE_SIZE):
            has_no_trade_or_reduce_size = True
            break
            
    assert has_no_trade_or_reduce_size, "Sample report must contain at least one NO_TRADE or REDUCE_SIZE decision."
    
    # 3. Assert reason_codes / no_trade_if are preserved correctly
    eurusd_dec = next((d for d in report.decisions if d.symbol == "EURUSD"), None)
    assert eurusd_dec is not None
    
    assert ReasonCode.W1_D1_CONFLICT in eurusd_dec.no_trade_if
    assert ReasonCode.PRICE_IN_MIDDLE_OF_RANGE in eurusd_dec.no_trade_if
