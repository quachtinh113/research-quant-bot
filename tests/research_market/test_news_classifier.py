import pytest
from src.research_market.news.news_schema import NewsHeadline, NewsImpact, NewsTopic
from src.research_market.news.news_classifier import NewsClassifier
from src.research_market.schemas import RiskMode, ReasonCode

@pytest.fixture
def classifier():
    return NewsClassifier()

def test_harden_cpi_fed_headline(classifier):
    headline = NewsHeadline(
        headline="Forecasting the upcoming week: US Dollar weakens ahead of key US CPI data and Fed speeches",
        timestamp="2026-05-10T10:00:00Z",
        source="FXStreet",
        category="Macro"
    )
    context = classifier.classify(headline)
    
    assert context.macro_impact == NewsImpact.HIGH_IMPACT
    assert NewsTopic.CPI in context.topics
    assert NewsTopic.FED in context.topics
    assert NewsTopic.DXY in context.topics
    assert "EURUSD" in context.affected_assets
    assert "XAUUSD" in context.affected_assets
    assert "BTCUSD" in context.affected_assets
    assert context.risk_level == RiskMode.REDUCED_SIZE
    assert ReasonCode.HIGH_IMPACT_NEWS_SOON in context.reason_codes

def test_harden_crypto_reg_headline(classifier):
    headline = NewsHeadline(
        headline="SEC Chair Paul Atkins pushes for tailored crypto rules for on-chain markets",
        timestamp="2026-05-10T11:00:00Z",
        source="Reuters",
        category="Crypto"
    )
    context = classifier.classify(headline)
    
    assert context.macro_impact == NewsImpact.HIGH_IMPACT
    assert NewsTopic.CRYPTO_REGULATION in context.topics
    assert "BTCUSD" in context.affected_assets

def test_harden_gold_middle_east_headline(classifier):
    headline = NewsHeadline(
        headline="Gold swells as Middle East peace hopes hit the US Dollar",
        timestamp="2026-05-10T12:00:00Z",
        source="Bloomberg",
        category="Commodities"
    )
    context = classifier.classify(headline)
    
    assert NewsTopic.GOLD in context.topics
    assert NewsTopic.GEOPOLITICAL_RISK in context.topics
    assert "XAUUSD" in context.affected_assets
    assert "USDJPY" in context.affected_assets
    assert "USDCHF" in context.affected_assets
    assert context.macro_impact == NewsImpact.HIGH_IMPACT

def test_harden_usdjpy_safe_haven_headline(classifier):
    headline = NewsHeadline(
        headline="USD/JPY slides toward 156.60 as safe-haven Yen gains on Middle East tensions",
        timestamp="2026-05-10T13:00:00Z",
        source="FXStreet",
        category="Forex"
    )
    context = classifier.classify(headline)
    
    assert NewsTopic.JPY_SAFE_HAVEN in context.topics
    assert NewsTopic.GEOPOLITICAL_RISK in context.topics
    assert "USDJPY" in context.affected_assets
    assert "XAUUSD" in context.affected_assets

def test_harden_oil_hormuz_headline(classifier):
    headline = NewsHeadline(
        headline="WTI declines as US-Iran deal hopes and Hormuz outlook weigh on oil",
        timestamp="2026-05-10T14:00:00Z",
        source="Bloomberg",
        category="Energy"
    )
    context = classifier.classify(headline)
    
    assert NewsTopic.OIL in context.topics
    assert NewsTopic.HORMUZ in context.topics
    assert NewsTopic.GEOPOLITICAL_RISK in context.topics
    assert "US30" in context.affected_assets
    assert "XAUUSD" in context.affected_assets
    assert "USDJPY" in context.affected_assets

def test_harden_cftc_headline(classifier):
    headline = NewsHeadline(
        headline="United States CFTC Gold NC Net Positions climbed",
        timestamp="2026-05-10T15:00:00Z",
        source="Reuters",
        category="Positioning"
    )
    context = classifier.classify(headline)
    
    assert NewsTopic.CFTC_POSITIONING in context.topics
    assert "XAUUSD" in context.affected_assets
    assert context.macro_impact == NewsImpact.MEDIUM_IMPACT

def test_harden_eth_whale_headline(classifier):
    headline = NewsHeadline(
        headline="Ethereum Price Forecast: ETH recovers $2,300 despite sustained whale selling pressure",
        timestamp="2026-05-10T16:00:00Z",
        source="FXStreet",
        category="Crypto"
    )
    context = classifier.classify(headline)
    
    assert NewsTopic.CRYPTO in context.topics
    assert "BTCUSD" in context.affected_assets
    assert context.macro_impact == NewsImpact.MEDIUM_IMPACT

def test_harden_low_relevance(classifier):
    headline = NewsHeadline(
        headline="Local park to host community event on Saturday",
        timestamp="2026-05-10T17:00:00Z",
        source="Local",
        category="Community"
    )
    context = classifier.classify(headline)
    assert context.macro_impact == NewsImpact.LOW_IMPACT
    assert len(context.topics) == 0
