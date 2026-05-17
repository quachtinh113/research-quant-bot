# Market Research Advisory Bot - Operator Runbook

This runbook provides essential instructions for operating the Market Research Advisory Bot (V9).

## 🚀 Quick Start

### 1. Run Telegram Advisory (Dry-Run)
Use this to preview the advisory message without sending it to Telegram. No credentials required.
```powershell
$env:PYTHONPATH="."
python scripts/run_telegram_smoke_test.py --dry-run
```

### 2. Run Telegram Advisory (Live)
Sends the macro-enhanced report to the configured Telegram channel. Requires `.env`.
```powershell
$env:PYTHONPATH="."
python scripts/run_telegram_smoke_test.py
```

### 3. Run Daily Advisory (Formalized)
Use this script for standard daily broadcasting. It prioritizes the latest snapshot-built reports (`reports/`) before falling back to samples.
```powershell
$env:PYTHONPATH="."
# Preview only
python scripts/run_daily_market_advisory.py --dry-run

# Broadcast to Telegram (requires .env)
python scripts/run_daily_market_advisory.py --send-telegram
```

### 4. Local Snapshot Monitoring (Phase 3.1)
The system can now monitor local "inbox" folders for new news and calendar data.
- **News Inbox:** `data/inbox/news/`
- **Calendar Inbox:** `data/inbox/calendar/`

To process new snapshots, the system scans these folders, validates the JSON content, deduplicates entries, and sorts them by time.

**Manual Trigger Example:**
```python
from src.research_market.monitoring.local_snapshot_monitor import LocalSnapshotMonitor
monitor = LocalSnapshotMonitor("data/inbox")
result = monitor.scan_and_process()
print(f"Processed {result.processed_count} items with {result.duplicate_count} duplicates.")
```

### 5. Build Macro Advisory Pipeline (Phase 3.2)
This script automates the full enrichment chain from local snapshots to a final AI-enhanced report.
- **Input:** `data/inbox/news/`, `data/inbox/calendar/`
- **Output:** `reports/latest_ai_macro_market_research_report.json`

**Command:**
```powershell
$env:PYTHONPATH="."
python scripts/build_macro_advisory_from_snapshots.py
```

### 6. Run FastAPI Report Server
Exposes reports via a read-only API for dashboards.
```powershell
$env:PYTHONPATH="."
uvicorn src.research_market.api.report_api:app --reload --port 8000
```

## 📊 Accessing Reports

- **List AI Reports:** `GET http://localhost:8000/ai-macro-reports`
- **Latest AI Report:** `GET http://localhost:8000/ai-macro-reports/latest`
- **Specific Report:** `GET http://localhost:8000/ai-macro-reports/{filename}.json`

## 🧪 Validation and Testing

### Run All Relevant Tests
```powershell
$env:PYTHONPATH="."
pytest tests/research_market/
```

### Validate a Report JSON
The scripts and API automatically validate reports against Pydantic schemas. If a report is invalid, you will see a `ValidationError` or a `422 Unprocessable Entity` response.

## 🛠️ Troubleshooting

### 1. `.env` file is missing
- **Symptoms:** Live Telegram send fails with "Error: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set".
- **Action:** Create a `.env` file in the project root based on `.env.example`. Ensure no quotes are used around values.

### 2. Report JSON is invalid
- **Symptoms:** API returns `422` or script fails with `ValidationError`.
- **Action:** Check `sample_reports/` for formatting errors. Ensure `MacroAdvisoryContext` and `AIAdvisoryOutput` fields are present in enhanced reports.

### 3. AI Advisory fails (API Error/Timeout)
- **Symptoms:** Report shows "AI Analysis failed" or "Fallback triggered".
- **Action:** The system automatically falls back to rule-based advisory. Check your `MACRO_AI_API_KEY` and network connectivity.

### 4. Calendar says `NO_TRADE`
- **Symptoms:** Advisory shows `🛑 NO_TRADE` and `NO_TRADE_BEFORE_EVENT`.
- **Action:** **STAY ASIDE.** This is a high-priority risk rule. The system blocks all trade permissions until the high-impact event passes.

## ⚠️ Safety Reminder
This bot is **ADVISORY ONLY**. It does not execute trades. Always verify decisions against your manual trading plan.
