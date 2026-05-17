from typing import List, Set
from src.research_market.news.news_schema import NewsHeadline, NewsContext, NewsImpact, NewsTopic
from src.research_market.schemas import RiskMode, ReasonCode

class NewsClassifier:
    """
    Classifies market news headlines into macro impact, topics, and affected assets.
    Provides advisory risk levels for the V9 Quant system.
    """
    
    TOPIC_KEYWORDS = {
        NewsTopic.CPI: ["CPI", "CONSUMER PRICE INDEX", "INFLATION"],
        NewsTopic.PPI: ["PPI", "PRODUCER PRICE INDEX"],
        NewsTopic.NFP: ["NFP", "NON-FARM PAYROLLS", "PAYROLLS", "UNEMPLOYMENT"],
        NewsTopic.FED: ["FED", "FEDERAL RESERVE", "POWELL", "FED SPEECHES"],
        NewsTopic.FOMC: ["FOMC", "INTEREST RATE", "MINUTES"],
        NewsTopic.DXY: ["DXY", "DOLLAR INDEX", "USD", "US DOLLAR", "GREENBACK"],
        NewsTopic.US10Y: ["US10Y", "YIELDS", "10-YEAR", "TREASURIES"],
        NewsTopic.GOLD: ["GOLD", "XAU"],
        NewsTopic.OIL: ["OIL", "CRUDE", "WTI", "ENERGY"],
        NewsTopic.HORMUZ: ["HORMUZ"],
        NewsTopic.WAR: ["WAR", "CONFLICT", "ATTACK", "MILITARY", "PEACE HOPES", "TENSIONS"],
        NewsTopic.BTC: ["BTC", "BITCOIN", "CRYPTO"],
        NewsTopic.CRYPTO: ["ETHEREUM", "ETH", "WHALE", "CRYPTO"],
        NewsTopic.CRYPTO_REGULATION: ["REGULATION", "SEC", "ETF", "RULES"],
        NewsTopic.JPY_SAFE_HAVEN: ["JPY", "YEN", "SAFE-HAVEN", "SAFE HAVEN"],
        NewsTopic.CFTC_POSITIONING: ["CFTC", "COMMITMENT OF TRADERS", "POSITIONING", "NC NET POSITIONS"],
        NewsTopic.GEOPOLITICAL_RISK: ["GEOPOLITICAL", "TENSIONS", "MIDDLE EAST", "IRAN"]
    }

    ASSET_MAP = {
        "USD": ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "XAUUSD", "BTCUSD", "US30", "US100", "US500"],
        "XAU": ["XAUUSD"],
        "BTC": ["BTCUSD"],
        "JPY": ["USDJPY"],
        "GOLD": ["XAUUSD"],
        "EQUITIES": ["US30", "US100", "US500"],
        "SAFE_HAVEN": ["USDJPY", "USDCHF", "XAUUSD"]
    }

    HIGH_IMPACT_TOPICS = {
        NewsTopic.CPI, NewsTopic.NFP, NewsTopic.FOMC, NewsTopic.WAR, NewsTopic.HORMUZ, 
        NewsTopic.CRYPTO_REGULATION, NewsTopic.GEOPOLITICAL_RISK
    }
    
    MEDIUM_IMPACT_TOPICS = {
        NewsTopic.FED, NewsTopic.PPI, NewsTopic.US10Y, NewsTopic.OIL, 
        NewsTopic.CFTC_POSITIONING, NewsTopic.CRYPTO
    }

    def classify(self, news: NewsHeadline) -> NewsContext:
        headline_upper = news.headline.upper()
        detected_topics = self._detect_topics(headline_upper)
        
        impact = self._determine_impact(detected_topics)
        affected_assets = self._map_assets(detected_topics, headline_upper)
        
        risk_level = RiskMode.NORMAL
        reason_codes = []
        advisory = "Trading as usual."

        if impact == NewsImpact.HIGH_IMPACT:
            risk_level = RiskMode.REDUCED_SIZE 
            reason_codes.append(ReasonCode.HIGH_IMPACT_NEWS_SOON)
            advisory = "HIGH VOLATILITY EXPECTED. REDUCE SIZE OR WAIT FOR STABILITY."
        elif impact == NewsImpact.MEDIUM_IMPACT:
            risk_level = RiskMode.REDUCED_SIZE
            advisory = "Increased market activity detected. Caution advised."

        return NewsContext(
            headline=news.headline,
            topics=list(detected_topics),
            macro_impact=impact,
            affected_assets=list(affected_assets),
            risk_level=risk_level,
            bot_v9_advisory=advisory,
            reason_codes=reason_codes
        )

    def _detect_topics(self, headline: str) -> Set[NewsTopic]:
        detected = set()
        for topic, keywords in self.TOPIC_KEYWORDS.items():
            if any(kw in headline for kw in keywords):
                detected.add(topic)
        return detected

    def _determine_impact(self, topics: Set[NewsTopic]) -> NewsImpact:
        if any(t in self.HIGH_IMPACT_TOPICS for t in topics):
            return NewsImpact.HIGH_IMPACT
        if any(t in self.MEDIUM_IMPACT_TOPICS for t in topics):
            return NewsImpact.MEDIUM_IMPACT
        return NewsImpact.LOW_IMPACT

    def _map_assets(self, topics: Set[NewsTopic], headline: str) -> Set[str]:
        assets = set()
        
        # USD mapping
        usd_indicators = {NewsTopic.CPI, NewsTopic.PPI, NewsTopic.NFP, NewsTopic.FED, NewsTopic.FOMC, NewsTopic.DXY, NewsTopic.US10Y}
        if any(t in usd_indicators for t in topics):
            assets.update(self.ASSET_MAP["USD"])
            
        # Gold mapping
        if NewsTopic.GOLD in topics or "XAU" in headline:
            assets.update(self.ASSET_MAP["GOLD"])
            
        # Crypto mapping
        crypto_indicators = {NewsTopic.BTC, NewsTopic.CRYPTO, NewsTopic.CRYPTO_REGULATION}
        if any(t in crypto_indicators for t in topics):
            assets.update(self.ASSET_MAP["BTC"])
            
        # Safe Haven / Geopolitical mapping
        safe_haven_indicators = {NewsTopic.JPY_SAFE_HAVEN, NewsTopic.GEOPOLITICAL_RISK, NewsTopic.WAR}
        if any(t in safe_haven_indicators for t in topics):
            assets.update(self.ASSET_MAP["SAFE_HAVEN"])
            
        # Oil mapping (Oil affects Gold and Equities and USDJPY per prompt)
        if NewsTopic.OIL in topics or NewsTopic.HORMUZ in topics:
            assets.update(self.ASSET_MAP["EQUITIES"])
            assets.add("XAUUSD")
            assets.add("USDJPY")

        # Specific headline checks
        if "USD/JPY" in headline:
            assets.add("USDJPY")
        if "USD" in headline or "US DOLLAR" in headline:
            assets.update(self.ASSET_MAP["USD"])

        # Filter to only allowed assets
        allowed_assets = {"XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "USDCHF", "BTCUSD", "US30", "US100", "US500"}
        return assets.intersection(allowed_assets)
