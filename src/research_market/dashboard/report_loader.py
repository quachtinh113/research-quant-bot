import json
from pathlib import Path
from typing import Union
from pydantic import ValidationError
from src.research_market.schemas import MarketResearchReport

def load_market_research_report(path: Union[str, Path]) -> MarketResearchReport:
    """
    Loads and validates a MarketResearchReport from a JSON file locally.
    Does not mutate data or execute logic.
    """
    file_path = Path(path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Report file not found: {file_path}")
        
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            raw_data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format in {file_path}: {str(e)}")
            
    # Let Pydantic validate the strict schema.
    # If invalid, it raises ValidationError
    return MarketResearchReport.model_validate(raw_data)
