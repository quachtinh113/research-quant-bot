import os
import sys
import argparse
import json
from pathlib import Path
from unittest.mock import patch

# Add project root to path for direct script execution
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.research_market.dashboard.report_loader import load_market_research_report
from src.research_market.telegram_formatter import TelegramFormatter
from src.research_market.telegram_sender import TelegramSender
from src.research_market.news.news_schema import NewsHeadline
from src.research_market.calendar.economic_calendar_schema import EconomicEvent
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedReportGenerator, MacroEnhancedMarketResearchReport
from src.research_market.ai.ai_advisory_schema import AIAdvisoryOutput, Sentiment, RiskSentiment

def safe_load_env():
    """Safely parse .env without external dependencies."""
    env_path = project_root / ".env"
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" in line:
                        k, v = line.split("=", 1)
                        os.environ[k.strip()] = v.strip()

def run_smoke_test(args=None):
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
        
    parser = argparse.ArgumentParser(description="Macro-Enhanced Telegram Advisory Runner")
    
    # Default paths
    ai_report_default = project_root / "sample_reports" / "ai_macro_enhanced_market_research_report.json"
    macro_report_default = project_root / "sample_reports" / "macro_enhanced_market_research_report.json"
    base_report_default = project_root / "sample_reports" / "valid_market_research_report.json"

    parser.add_argument(
        "--report-path",
        type=str,
        help="Path to the MarketResearchReport JSON file (technical or macro-enhanced)."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run without hitting the Telegram API or requiring credentials."
    )
    parser.add_argument(
        "--enable-ai",
        action="store_true",
        default=True,
        help="Enable AI-enhanced advisory generation if loading a base report."
    )
    
    parsed_args = parser.parse_args(args)
    
    # Determine which report to load
    report_path = None
    if parsed_args.report_path:
        report_path = Path(parsed_args.report_path)
    elif ai_report_default.exists():
        report_path = ai_report_default
    elif macro_report_default.exists():
        report_path = macro_report_default
    else:
        report_path = base_report_default

    if not report_path.exists():
        print(f"❌ Error: Report file not found. Checked: {report_path}")
        sys.exit(1)
        
    try:
        display_path = report_path.relative_to(project_root)
    except ValueError:
        display_path = report_path

    print(f"Loading report from: {display_path}")
    
    try:
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Check if it's already a macro-enhanced report
        if "ai_macro_advisory" in data or "macro_advisory_context" in data:
            report = MacroEnhancedMarketResearchReport(**data)
            print("✅ Macro-enhanced report loaded successfully.")
            # For formatting, if it's already enhanced, we use the embedded macro_advisory_context for news display
            news_ctx = report.macro_advisory_context
            ai_advisory = report.ai_macro_advisory
        else:
            # Fallback to base report and build enrichment on the fly
            base_report = load_market_research_report(report_path)
            print("✅ Base report loaded. Building macro enrichment on the fly...")
            
            generator = MacroEnhancedReportGenerator()
            news_items = []
            news_path = project_root / "sample_news" / "mt5_fxstreet_headlines.json"
            if news_path.exists():
                with open(news_path, "r", encoding="utf-8") as nf:
                    news_items = [NewsHeadline(**item) for item in json.load(nf)]
            
            calendar_events = []
            calendar_path = project_root / "sample_calendar" / "economic_calendar_sample.json"
            if calendar_path.exists():
                with open(calendar_path, "r", encoding="utf-8") as cf:
                    calendar_events = [EconomicEvent(**item) for item in json.load(cf)]

            # Mock AI if needed
            with patch("src.research_market.ai.ai_macro_analyst.AIMacroAnalyst.analyze") as mock_analyze:
                mock_analyze.return_value = AIAdvisoryOutput(
                    ai_macro_summary="On-the-fly AI analysis of current macro trends.",
                    usd_bias=Sentiment.BULLISH,
                    gold_bias=Sentiment.BEARISH,
                    btc_bias=Sentiment.NEUTRAL,
                    risk_sentiment=RiskSentiment.MIXED,
                    affected_assets=["XAUUSD"],
                    bot_v9_advisory="REDUCE_SIZE",
                    manual_trading_advisory="Caution advised.",
                    confidence_score=80,
                    is_low_confidence=False,
                    source="AI_ON_THE_FLY"
                )
                report = generator.generate(base_report, news_items, calendar_events, enable_ai=parsed_args.enable_ai)
            
            news_ctx = generator.news_builder.build(news_items)
            ai_advisory = report.ai_macro_advisory
            print("✅ Macro enrichment completed.")

        # Format report
        html_message = TelegramFormatter.format_report(
            report, 
            news_context=news_ctx,
            ai_advisory=ai_advisory
        )
        print(f"✅ Report formatted into HTML successfully. Length: {len(html_message)} chars.")
        
    except Exception as e:
        print(f"❌ Error: Failed to load or validate report. Details: {str(e)}")
        sys.exit(1)
    
    if parsed_args.dry_run:
        print("\n--- DRY RUN PREVIEW ---")
        preview_limit = 1500
        preview = html_message[:preview_limit] + "..." if len(html_message) > preview_limit else html_message
        print(preview)
        print("--- END PREVIEW ---")
        print("\n✅ Dry run complete. No Telegram message was sent.")
        return

    # Check env for live send
    safe_load_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    
    if not token or not chat_id:
        print("❌ Error: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set in .env for live testing.")
        sys.exit(1)
        
    sender = TelegramSender()
    print("🚀 Sending to Telegram via API...")
    result = sender.send(html_message)
    
    if result.success:
        print("🎉 Smoke test passed! Message sent to Telegram successfully.")
    else:
        print(f"❌ Smoke test failed! Error: {result.error_type}")
        print(f"Details: {result.message}")
        sys.exit(1)

if __name__ == "__main__":
    run_smoke_test()
