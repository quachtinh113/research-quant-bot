import os
import json
from pathlib import Path
from typing import List

from src.research_market.dashboard.report_loader import load_market_research_report
from src.research_market.schemas import MarketResearchReport
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedMarketResearchReport

class ReportRepository:
    def __init__(self, reports_dir: str):
        self.reports_dir = Path(reports_dir).resolve()
        
    def _is_safe_path(self, path: Path) -> bool:
        try:
            # We use resolve() to handle potential relative paths or symlinks
            # Then check if the resolved target path starts with the reports_dir path
            resolved_target = path.resolve()
            return self.reports_dir in resolved_target.parents or resolved_target == self.reports_dir
        except Exception:
            return False

    def list_reports(self) -> List[str]:
        if not self.reports_dir.exists():
            return []
        
        files = []
        for file in self.reports_dir.glob("*.json"):
            # Exclude AI reports from the base report list if they are mixed
            if "ai_macro" not in file.name:
                files.append(file.name)
        # Sort descending so the latest is first
        files.sort(reverse=True)
        return files

    def list_ai_macro_reports(self) -> List[str]:
        if not self.reports_dir.exists():
            return []
        
        files = []
        for file in self.reports_dir.glob("*ai_macro*.json"):
            files.append(file.name)
        # Sort descending so the latest is first
        files.sort(reverse=True)
        return files

    def get_report(self, report_id: str) -> MarketResearchReport:
        if not report_id.endswith(".json"):
            report_id += ".json"
            
        target_path = (self.reports_dir / report_id).resolve()
        
        if not self._is_safe_path(target_path):
            raise PermissionError("Path traversal is not allowed.")
            
        if not target_path.exists():
            raise FileNotFoundError(f"Report not found: {report_id}")
            
        # Validates against MarketResearchReport Pydantic schema intrinsically
        return load_market_research_report(target_path)

    def get_ai_macro_report(self, report_id: str) -> MacroEnhancedMarketResearchReport:
        if not report_id.endswith(".json"):
            report_id += ".json"
            
        target_path = (self.reports_dir / report_id).resolve()
        
        if not self._is_safe_path(target_path):
            raise PermissionError("Path traversal is not allowed.")
            
        if not target_path.exists():
            raise FileNotFoundError(f"AI Macro report not found: {report_id}")
            
        with open(target_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Strict validation against MacroEnhancedMarketResearchReport
        return MacroEnhancedMarketResearchReport(**data)

    def get_latest_report(self) -> MarketResearchReport:
        reports = self.list_reports()
        if not reports:
            raise FileNotFoundError("No reports available.")
            
        return self.get_report(reports[0])

    def get_latest_ai_macro_report(self) -> MacroEnhancedMarketResearchReport:
        reports = self.list_ai_macro_reports()
        if not reports:
            raise FileNotFoundError("No AI macro reports available.")
            
        return self.get_ai_macro_report(reports[0])
