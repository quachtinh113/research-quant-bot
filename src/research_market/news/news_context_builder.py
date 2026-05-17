from typing import List, Set
from pydantic import BaseModel, ConfigDict
from src.research_market.news.news_schema import NewsHeadline, NewsContext, NewsImpact, NewsTopic
from src.research_market.news.news_classifier import NewsClassifier
from src.research_market.schemas import RiskMode, ReasonCode

class AggregatedNewsContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    top_headlines: List[str]
    detected_topics: List[NewsTopic]
    affected_assets: List[str]
    high_impact_count: int
    medium_impact_count: int
    low_impact_count: int
    overall_news_risk: RiskMode
    macro_impact_summary: str
    bot_v9_advisory: str
    reason_codes: List[ReasonCode]

class NewsContextBuilder:
    """
    Aggregates multiple news headlines into a structured advisory context.
    """
    
    def __init__(self, classifier: NewsClassifier = None):
        self.classifier = classifier or NewsClassifier()

    def build(self, news_list: List[NewsHeadline]) -> AggregatedNewsContext:
        if not news_list:
            return self._build_empty_context()

        contexts = [self.classifier.classify(news) for news in news_list]
        
        top_headlines = [news.headline for news in news_list]
        detected_topics: Set[NewsTopic] = set()
        affected_assets: Set[str] = set()
        
        high_count = 0
        medium_count = 0
        low_count = 0
        
        for ctx in contexts:
            detected_topics.update(ctx.topics)
            affected_assets.update(ctx.affected_assets)
            
            if ctx.macro_impact == NewsImpact.HIGH_IMPACT:
                high_count += 1
            elif ctx.macro_impact == NewsImpact.MEDIUM_IMPACT:
                medium_count += 1
            else:
                low_count += 1

        overall_news_risk = RiskMode.NORMAL
        reason_codes: Set[ReasonCode] = set()
        bot_v9_advisory = "Trading conditions are normal based on recent news."

        if high_count > 0:
            overall_news_risk = RiskMode.REDUCED_SIZE
            reason_codes.add(ReasonCode.HIGH_IMPACT_NEWS_SOON)
            
            if high_count > 1:
                bot_v9_advisory = "WAIT_CONFIRMATION_OR_REDUCE_SIZE: Multiple high-impact events detected."
            else:
                bot_v9_advisory = "REDUCE_SIZE: High-impact news detected. Volatility expected."
        elif medium_count > 0:
            overall_news_risk = RiskMode.REDUCED_SIZE
            bot_v9_advisory = "CAUTION: Medium-impact news detected. Monitor for volatility."

        summary = f"Detected {high_count} HIGH, {medium_count} MEDIUM, and {low_count} LOW impact headlines."

        return AggregatedNewsContext(
            top_headlines=top_headlines,
            detected_topics=sorted(list(detected_topics)),
            affected_assets=sorted(list(affected_assets)),
            high_impact_count=high_count,
            medium_impact_count=medium_count,
            low_impact_count=low_count,
            overall_news_risk=overall_news_risk,
            macro_impact_summary=summary,
            bot_v9_advisory=bot_v9_advisory,
            reason_codes=sorted(list(reason_codes))
        )

    def _build_empty_context(self) -> AggregatedNewsContext:
        return AggregatedNewsContext(
            top_headlines=[],
            detected_topics=[],
            affected_assets=[],
            high_impact_count=0,
            medium_impact_count=0,
            low_impact_count=0,
            overall_news_risk=RiskMode.NORMAL,
            macro_impact_summary="No news headlines provided.",
            bot_v9_advisory="No news data available.",
            reason_codes=[]
        )
