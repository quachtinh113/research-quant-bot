import os
import sys
import argparse
import json
from pathlib import Path
from typing import Optional

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.research_market.dashboard.report_loader import load_market_research_report
from src.research_market.telegram_formatter import TelegramFormatter
from src.research_market.telegram_sender import TelegramSender
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedMarketResearchReport

def safe_load_env():
    """Safely load .env variables."""
    env_path = project_root / ".env"
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ[k.strip()] = v.strip()

def get_report_path(custom_path: Optional[str] = None) -> Path:
    """Determine which report to load based on availability and priority."""
    if custom_path:
        p = Path(custom_path)
        if p.exists():
            return p
        raise FileNotFoundError(f"Custom report path not found: {custom_path}")

    # Priority list
    priorities = [
        "reports/latest_ai_macro_market_research_report.json",
        "sample_reports/ai_macro_enhanced_market_research_report.json",
        "sample_reports/macro_enhanced_market_research_report.json",
        "sample_reports/valid_market_research_report.json"
    ]
    
    for rel_path in priorities:
        p = project_root / rel_path
        if p.exists():
            return p
            
    raise FileNotFoundError("No valid market research report found in default locations.")

def run_daily_advisory(args=None):
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')

    parser = argparse.ArgumentParser(description="V9 Daily Market Research Advisory Runner")
    parser.add_argument("--report-path", type=str, help="Path to specific report JSON.")
    parser.add_argument("--dry-run", action="store_true", help="Print preview without sending.")
    parser.add_argument("--send-telegram", action="store_true", help="Send advisory to Telegram.")
    
    parsed_args = parser.parse_args(args)
    
    try:
        report_file = get_report_path(parsed_args.report_path)
        print(f"📄 Loading report: {report_file.name}")
        
        with open(report_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Determine model type for validation
        if "ai_macro_advisory" in data or "macro_advisory_context" in data:
            report = MacroEnhancedMarketResearchReport(**data)
            news_ctx = getattr(report, "macro_advisory_context", None)
            ai_advisory = getattr(report, "ai_macro_advisory", None)
            print("✅ Macro-Enhanced report validated.")
        else:
            report = load_market_research_report(report_file)
            news_ctx = None
            ai_advisory = None
            print("✅ Base technical report validated.")

        # Format
        html_message = TelegramFormatter.format_report(
            report, 
            news_context=news_ctx,
            ai_advisory=ai_advisory
        )
        
        if parsed_args.dry_run or not parsed_args.send_telegram:
            print("\n--- 📝 ADVISORY PREVIEW ---")
            print(html_message)
            print("--- END PREVIEW ---")
            print("\n✅ Dry-run complete. Use --send-telegram to broadcast.")
            return

        # Live Send
        safe_load_env()
        token = os.environ.get("TELEGRAM_BOT_TOKEN")
        chat_id = os.environ.get("TELEGRAM_CHAT_ID")
        
        if not token or not chat_id:
            print("❌ Error: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set for live send.")
            sys.exit(1)
            
        sender = TelegramSender()
        print("🚀 Sending advisory to Telegram...")
        result = sender.send(html_message)
        
        if result.success:
            print("🎉 Daily advisory sent successfully!")
        else:
            print(f"❌ Failed to send: {result.error_type} - {result.message}")
            sys.exit(1)

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    run_daily_advisory()
