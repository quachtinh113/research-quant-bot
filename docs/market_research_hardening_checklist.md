# Market Research Advisory Bot - Hardening Checklist

This document outlines the strict security and operational boundaries of the V9 Market Research system.

## 🛡️ Security Guarantees

- [x] **No Execution:** The system contains zero functions to place, modify, or close trades.
- [x] **No Broker Calls:** There are no active connections to MT5, Binance, or other broker APIs in this layer.
- [x] **Import Isolation:** Static analysis confirms no imports from `execution`, `adapter`, or `mt5` modules within the research layer.
- [x] **No Token Leakage:** Credentials (Telegram Token, AI Key) are loaded via environment variables and never logged or displayed.
- [x] **Read-Only API:** FastAPI server only supports `GET` methods. `POST`, `PUT`, `DELETE` are explicitly unsupported and blocked.

## ⚖️ Integrity Rules

- [x] **Rule-Based Authority:** AI analysis can NEVER override rule-based risk blocks (e.g., Calendar `NO_TRADE` always wins).
- [x] **No Permission Mutation:** The system reads `bot_v9_permission` but never changes it based on AI sentiment.
- [x] **No Decision Mutation:** `final_decision` is preserved as-is from the technical engine; macro layers only add advisory context.
- [x] **Deterministic Fallback:** If AI confidence is < 70% or the service is unavailable, the system reverts to deterministic rule-based logic.

## 📋 Operational Boundaries

- **AI Advisory Limitations:** AI provides "Interpretative Sentiment" only. It is not a signal generator.
- **Telegram Advisory Limitations:** Telegram is a "Review Layer" for traders. It is not a remote control for the bot.
- **API Read-Only Contract:** The API serves static snapshots of validated reports. It does not provide real-time stream processing of tick data.
- **Path Safety:** All file operations are protected against path traversal (no `../` permitted).

## 🚀 Readiness for Automation

- [ ] Automated file watching for news ingestion.
- [ ] Scheduled polling for economic calendar updates.
- [ ] Health monitoring for AI API availability.
