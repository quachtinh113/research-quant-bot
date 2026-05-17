# Market Research Bot Specification
## For NowTrading Quant Core V9

## 1. Mission

Market Research Bot is not an execution bot.

Its mission is to analyze market context and provide structured advisory output for:

- Bot V9
- Manual trading
- Risk Engine
- Daily/weekly trading preparation

It must never send orders directly to MT5, Binance, or any broker.

---

## 2. Core Philosophy

1. Regime before Signal.
2. Signal before Position.
3. Risk before Execution.
4. NO_TRADE is a valid output.
5. Do not predict blindly.
6. Do not FOMO.
7. Do not trade against W1/D1 bias without explicit confirmation.
8. Risk Engine has final veto power.
9. AI can analyze, score, warn, and recommend — but cannot execute.
10. Every decision must be auditable.

---

## 3. Supported Markets

### Metals
- XAUUSD

### Forex
- EURUSD
- GBPUSD
- USDJPY
- USDCHF
- AUDUSD
- NZDUSD

### Crypto
- BTCUSD

### Indices
- US30
- US100
- US500

---

## 4. Required Timeframes

The bot must analyze:

- W1: major trend and strategic bias
- D1: weekly/daily trading bias
- H4: transition and structure
- H1: intraday operating trend
- M15: setup confirmation
- M5/M3: execution trigger reference only

---

## 5. Analysis Flow

The bot must follow this exact flow:

DATA
→ MACRO CONTEXT
→ W1/D1 BIAS
→ REGIME ENGINE
→ SCENARIO ENGINE
→ BOT V9 PERMISSION
→ MANUAL TRADING PLAN
→ RISK CHECK
→ FINAL DECISION

The bot must not skip directly to BUY/SELL.

---

## 6. Macro Context Engine

The bot must analyze:

- DXY
- US10Y
- Fed tone
- CPI / PPI / NFP / FOMC / Retail Sales
- Risk-on / Risk-off
- Geopolitical risk
- Gold safe-haven flow
- BTC risk appetite
- Equity index sentiment

Output example:

```json
{
  "macro_regime": "USD_WEAK_RISK_OFF",
  "dxy_bias": "BEARISH",
  "us10y_bias": "NEUTRAL",
  "gold_macro_bias": "BULLISH",
  "forex_macro_bias": "SELL_USD_SELECTIVELY",
  "btc_macro_bias": "CAUTION",
  "risk_level": "MEDIUM_HIGH"
}
```
