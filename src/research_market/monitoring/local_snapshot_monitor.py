import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Set, Tuple
from pydantic import BaseModel, ConfigDict
from src.research_market.news.news_schema import NewsHeadline
from src.research_market.calendar.economic_calendar_schema import EconomicEvent

class SnapshotMonitoringResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    news_items: List[NewsHeadline]
    calendar_events: List[EconomicEvent]
    invalid_files: List[str]
    duplicate_count: int
    processed_count: int
    warnings: List[str]

class LocalSnapshotMonitor:
    """
    Hardened monitoring layer that reads local JSON snapshots from inbox folders.
    Handles validation, deduplication, and deterministic sorting.
    """

    def __init__(self, inbox_root: str):
        self.inbox_root = Path(inbox_root)
        self.news_inbox = self.inbox_root / "news"
        self.calendar_inbox = self.inbox_root / "calendar"
        
        # Ensure directories exist if possible, but handle missing root safely
        try:
            self.news_inbox.mkdir(parents=True, exist_ok=True)
            self.calendar_inbox.mkdir(parents=True, exist_ok=True)
        except Exception:
            # Fallback if we can't create dirs (e.g. read-only filesystem)
            pass

    def scan_and_process(self) -> SnapshotMonitoringResult:
        news_items: List[NewsHeadline] = []
        calendar_events: List[EconomicEvent] = []
        invalid_files: List[str] = []
        warnings: List[str] = []
        duplicate_count = 0
        processed_count = 0

        # Process News
        raw_news, news_errors = self._load_json_files(self.news_inbox)
        invalid_files.extend(news_errors)
        
        # Deduplicate and validate news
        seen_news: Set[Tuple[str, str, str]] = set()
        for filename, item_data in raw_news:
            try:
                items = item_data if isinstance(item_data, list) else [item_data]
                for raw_item in items:
                    item = NewsHeadline(**raw_item)
                    key = (item.headline, item.timestamp, item.source)
                    if key not in seen_news:
                        seen_news.add(key)
                        news_items.append(item)
                        processed_count += 1
                    else:
                        duplicate_count += 1
            except Exception as e:
                msg = f"Schema error in {filename}: {str(e)}"
                warnings.append(msg)
                if filename not in invalid_files:
                    invalid_files.append(filename)

        # Process Calendar
        raw_calendar, calendar_errors = self._load_json_files(self.calendar_inbox)
        invalid_files.extend(calendar_errors)
        
        # Deduplicate and validate calendar
        seen_events: Set[Tuple[str, str, str]] = set()
        for filename, event_data in raw_calendar:
            try:
                events = event_data if isinstance(event_data, list) else [event_data]
                for raw_event in events:
                    event = EconomicEvent(**raw_event)
                    key = (event.event_name, event.timestamp, event.currency)
                    if key not in seen_events:
                        seen_events.add(key)
                        calendar_events.append(event)
                        processed_count += 1
                    else:
                        duplicate_count += 1
            except Exception as e:
                msg = f"Schema error in {filename}: {str(e)}"
                warnings.append(msg)
                if filename not in invalid_files:
                    invalid_files.append(filename)

        # Deterministic sorting (descending timestamp)
        news_items.sort(key=lambda x: (x.timestamp, x.headline, x.source), reverse=True)
        calendar_events.sort(key=lambda x: (x.timestamp, x.event_name, x.currency), reverse=True)

        return SnapshotMonitoringResult(
            news_items=news_items,
            calendar_events=calendar_events,
            invalid_files=sorted(list(set(invalid_files))),
            duplicate_count=duplicate_count,
            processed_count=processed_count,
            warnings=warnings
        )

    def _load_json_files(self, folder: Path) -> Tuple[List[Tuple[str, Any]], List[str]]:
        data_list = []
        errors = []
        
        if not folder.exists():
            return [], []

        # Sort files alphabetically for deterministic load order
        try:
            files = sorted(list(folder.glob("*.json")))
            for file in files:
                try:
                    with open(file, "r", encoding="utf-8") as f:
                        content = json.load(f)
                        data_list.append((file.name, content))
                except Exception as e:
                    errors.append(f"{file.name}: {str(e)}")
        except Exception as e:
            # Handle folder read errors safely
            pass
                
        return data_list, errors
