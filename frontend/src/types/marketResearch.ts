export interface MacroContext {
  macro_regime: string;
  dxy_bias: string;
  us10y_bias: string;
  gold_macro_bias: string;
  forex_macro_bias: string;
  btc_macro_bias: string;
  risk_level: string;
  high_impact_news: boolean;
  summary: string;
}

export interface ManualTradingPlan {
  bias: string;
  entry_zone: string | null;
  invalid_zone: string | null;
  entry_trigger: string | null;
  stop_loss_logic: string | null;
  take_profit_logic: string | null;
  dca_permission: string;
  do_not_trade_if: string[];
}

export interface SymbolDecision {
  symbol: string;
  macro_bias: string;
  w1_bias: string;
  d1_bias: string;
  h1_regime: string;
  m15_condition: string;
  final_bias: string;
  confidence_score: number;
  bot_v9_permission: string;
  manual_plan: ManualTradingPlan;
  risk_mode: string;
  dca_permission: string;
  invalid_if: string | null;
  no_trade_if: string[];
  final_decision: string;
}

export interface MarketResearchReport {
  timestamp: string;
  session: string;
  macro_context: MacroContext;
  decisions: SymbolDecision[];
}
