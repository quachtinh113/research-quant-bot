from datetime import datetime, timezone
from typing import List, Set, Optional
from src.research_market.calendar.economic_calendar_schema import EconomicEvent, EconomicCalendarContext, EventImpact
from src.research_market.schemas import RiskMode, ReasonCode

class EconomicCalendarClassifier:
    """
    Classifies economic calendar events and determines advisory risk levels.
    """

    ALLOWED_ASSETS = {"XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "USDCHF", "BTCUSD", "US30", "US100", "US500"}

    USD_ASSETS = {"XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "USDCHF", "BTCUSD", "US30", "US100", "US500"}
    JPY_ASSETS = {"USDJPY"}
    EUR_ASSETS = {"EURUSD"}
    GBP_ASSETS = {"GBPUSD"}

    ULTRA_HIGH_IMPACT_KEYWORDS = {"CPI", "NFP", "FOMC", "INTEREST RATE", "PAYROLLS"}

    def classify(self, events: List[EconomicEvent], current_time_iso: str) -> EconomicCalendarContext:
        now = datetime.fromisoformat(current_time_iso.replace("Z", "+00:00"))
        
        high_impact_events = [e for e in events if e.impact == EventImpact.HIGH_IMPACT]
        affected_assets: Set[str] = set()
        
        closest_event_minutes: Optional[int] = None
        risk_level = RiskMode.NORMAL
        reason_codes: Set[ReasonCode] = set()
        advisory = "Economic calendar is clear of high-impact events in the immediate window."

        for event in events:
            event_time = datetime.fromisoformat(event.timestamp.replace("Z", "+00:00"))
            diff_seconds = (event_time - now).total_seconds()
            diff_minutes = int(diff_seconds / 60)

            # Map affected assets for all events
            self._map_assets(event, affected_assets)

            # Only process risk for future events in a near window (e.g., 2 hours)
            if 0 <= diff_minutes <= 120:
                if closest_event_minutes is None or diff_minutes < closest_event_minutes:
                    closest_event_minutes = diff_minutes

                if event.impact == EventImpact.HIGH_IMPACT:
                    if diff_minutes <= 60 and event.currency == "USD":
                        risk_level = RiskMode.REDUCED_SIZE
                        reason_codes.add(ReasonCode.HIGH_IMPACT_NEWS_SOON)
                        advisory = "WAIT_CONFIRMATION_OR_NO_TRADE: High-impact USD event within 60 minutes."
                        
                    if diff_minutes <= 30 and any(kw in event.event_name.upper() for kw in self.ULTRA_HIGH_IMPACT_KEYWORDS):
                        advisory = "NO_TRADE_BEFORE_EVENT: Ultra high-impact event (CPI/NFP/FOMC) within 30 minutes."

        return EconomicCalendarContext(
            upcoming_events=events,
            high_impact_events=high_impact_events,
            affected_assets=sorted(list(affected_assets.intersection(self.ALLOWED_ASSETS))),
            time_to_event_minutes=closest_event_minutes,
            event_risk_level=risk_level,
            bot_v9_advisory=advisory,
            reason_codes=sorted(list(reason_codes))
        )

    def _map_assets(self, event: EconomicEvent, assets: Set[str]):
        name_upper = event.event_name.upper()
        currency = event.currency.upper()

        if currency == "USD":
            assets.update(self.USD_ASSETS)
        elif currency == "JPY" or "BOJ" in name_upper:
            assets.update(self.JPY_ASSETS)
        elif currency == "EUR" or "ECB" in name_upper:
            assets.update(self.EUR_ASSETS)
        elif currency == "GBP" or "BOE" in name_upper:
            assets.update(self.GBP_ASSETS)
        
        # Gold specificity
        if "GOLD" in name_upper:
            assets.add("XAUUSD")
