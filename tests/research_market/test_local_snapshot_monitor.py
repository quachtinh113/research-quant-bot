import pytest
import json
import tempfile
import os
from pathlib import Path
from src.research_market.monitoring.local_snapshot_monitor import LocalSnapshotMonitor

@pytest.fixture
def monitor_setup():
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        news_dir = tmp_path / "news"
        calendar_dir = tmp_path / "calendar"
        news_dir.mkdir()
        calendar_dir.mkdir()
        
        monitor = LocalSnapshotMonitor(tmp_dir)
        yield monitor, news_dir, calendar_dir

def test_load_valid_news_snapshot(monitor_setup):
    monitor, news_dir, _ = monitor_setup
    
    news_data = [
        {
            "headline": "US CPI data released",
            "timestamp": "2026-05-10T10:00:00Z",
            "source": "MT5",
            "category": "Macro"
        }
    ]
    
    with open(news_dir / "news1.json", "w") as f:
        json.dump(news_data, f)
        
    result = monitor.scan_and_process()
    assert len(result.news_items) == 1
    assert result.news_items[0].headline == "US CPI data released"
    assert result.processed_count == 1

def test_load_valid_calendar_snapshot(monitor_setup):
    monitor, _, cal_dir = monitor_setup
    
    cal_data = [
        {
            "event_name": "FOMC Meeting",
            "currency": "USD",
            "timestamp": "2026-05-10T14:00:00Z",
            "impact": "HIGH_IMPACT",
            "source": "ForexFactory"
        }
    ]
    
    with open(cal_dir / "cal1.json", "w") as f:
        json.dump(cal_data, f)
        
    result = monitor.scan_and_process()
    assert len(result.calendar_events) == 1
    assert result.calendar_events[0].event_name == "FOMC Meeting"

def test_deduplication(monitor_setup):
    monitor, news_dir, _ = monitor_setup
    
    # Same headline, timestamp, source
    news_item = {
        "headline": "Duplicate News",
        "timestamp": "2026-05-10T10:00:00Z",
        "source": "Reuters",
        "category": "Crypto"
    }
    
    with open(news_dir / "n1.json", "w") as f:
        json.dump([news_item], f)
    with open(news_dir / "n2.json", "w") as f:
        json.dump([news_item], f)
        
    result = monitor.scan_and_process()
    assert len(result.news_items) == 1
    assert result.duplicate_count == 1

def test_invalid_json_handling(monitor_setup):
    monitor, news_dir, _ = monitor_setup
    
    with open(news_dir / "bad.json", "w") as f:
        f.write("{ invalid json")
        
    result = monitor.scan_and_process()
    assert any("bad.json" in f for f in result.invalid_files)
    assert len(result.news_items) == 0

def test_invalid_schema_handling_recorded_in_invalid_files(monitor_setup):
    monitor, news_dir, _ = monitor_setup
    
    with open(news_dir / "wrong_schema.json", "w") as f:
        json.dump([{"wrong": "field"}], f)
        
    result = monitor.scan_and_process()
    assert len(result.news_items) == 0
    assert "wrong_schema.json" in result.invalid_files
    assert len(result.warnings) > 0

def test_deterministic_sorting(monitor_setup):
    monitor, news_dir, _ = monitor_setup
    
    n1 = {"headline": "Older", "timestamp": "2026-05-10T09:00:00Z", "source": "A", "category": "X"}
    n2 = {"headline": "Newer", "timestamp": "2026-05-10T11:00:00Z", "source": "B", "category": "Y"}
    
    with open(news_dir / "news.json", "w") as f:
        json.dump([n1, n2], f)
        
    result = monitor.scan_and_process()
    assert result.news_items[0].headline == "Newer"
    assert result.news_items[1].headline == "Older"

def test_safety_no_mutation(monitor_setup):
    monitor, news_dir, _ = monitor_setup
    
    p = news_dir / "safe.json"
    content = [{"headline": "Stay", "timestamp": "2026-05-10T10:00:00Z", "source": "S", "category": "C"}]
    with open(p, "w") as f:
        json.dump(content, f)
        
    monitor.scan_and_process()
    
    # Check if file still exists and content is same
    assert p.exists()
    with open(p, "r") as f:
        assert json.load(f) == content

def test_missing_folders_handled_safely():
    # Use a non-existent root
    monitor = LocalSnapshotMonitor("non_existent_root_12345")
    # Should not crash and return empty results
    result = monitor.scan_and_process()
    assert len(result.news_items) == 0
    assert len(result.calendar_events) == 0
    assert len(result.invalid_files) == 0

def test_empty_folders_handled_safely(monitor_setup):
    monitor, _, _ = monitor_setup
    result = monitor.scan_and_process()
    assert result.processed_count == 0
    assert len(result.news_items) == 0
    assert len(result.calendar_events) == 0

def test_no_execution_imports():
    import sys
    # Verify no execution modules are in sys.modules after importing monitor
    # (Simplified check)
    forbidden = ["src.execution", "src.adapter", "MetaTrader5", "binance"]
    for mod in forbidden:
        assert mod not in sys.modules or not sys.modules[mod]

def test_duplicate_calendar_events_count(monitor_setup):
    monitor, _, cal_dir = monitor_setup
    event = {
        "event_name": "FOMC",
        "currency": "USD",
        "timestamp": "2026-05-10T14:00:00Z",
        "impact": "HIGH_IMPACT",
        "source": "FF"
    }
    with open(cal_dir / "c1.json", "w") as f:
        json.dump([event], f)
    with open(cal_dir / "c2.json", "w") as f:
        json.dump([event], f)
        
    result = monitor.scan_and_process()
    assert len(result.calendar_events) == 1
    assert result.duplicate_count == 1
