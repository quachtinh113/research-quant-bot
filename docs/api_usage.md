# Market Research Bot API Usage

The Market Research Bot API is a strictly read-only FastAPI server designed to serve local `MarketResearchReport` JSON files securely.

## ⚠️ Security Constraints
- **READ ONLY:** This API contains zero endpoints for mutating data, sending Telegram messages, or interacting with execution logic.
- **NO EXECUTION:** It will never trigger trades or connect to MT5/Binance.
- **SAFE CORS:** CORS is locked to local development domains (`http://localhost:5173`, `http://127.0.0.1:5173`) using `GET` requests only.
- **PATH SAFETY:** Deep traversal injections (`../../`) are actively blocked by the `ReportRepository` and routing layer.

## How to Run the Server

Open your terminal in the workspace root (`NowTrading Quant Core V9`) and execute:

```bash
$env:PYTHONPATH="."
uvicorn src.research_market.api.report_api:app --reload --port 8000
```

## Available Endpoints

### 1. Health Check
Checks if the server is running.
- **URL:** `GET /health`
- **Response:** `{"status": "ok", "service": "market-research-report-api"}`

### 2. List Technical Reports
Returns a list of all available base report filenames.
- **URL:** `GET /reports`
- **Response:** `["valid_market_research_report.json"]`

### 3. Get Latest Technical Report
Returns the most recently generated base report.
- **URL:** `GET /reports/latest`

### 4. Get Specific Technical Report
Fetches a specific base report by its filename.
- **URL:** `GET /reports/{report_id}`

## 🧠 AI Macro-Enhanced Endpoints

These endpoints serve reports enriched with News, Economic Calendar, and AI interpretative layers.

### 5. List AI Macro Reports
Returns a list of all available AI-enhanced report filenames.
- **URL:** `GET /ai-macro-reports`
- **Response:** `["ai_macro_enhanced_market_research_report.json"]`

### 6. Get Latest AI Macro Report
Returns the most recently generated AI-enhanced report, validated against the `MacroEnhancedMarketResearchReport` schema.
- **URL:** `GET /ai-macro-reports/latest`

### 7. Get Specific AI Macro Report
Fetches a specific AI-enhanced report by its filename.
- **URL:** `GET /ai-macro-reports/{report_id}`
