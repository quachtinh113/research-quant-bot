from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict
from pathlib import Path
from pydantic import ValidationError

from src.research_market.api.report_repository import ReportRepository
from src.research_market.schemas import MarketResearchReport
from src.research_market.reports.macro_enhanced_report_generator import MacroEnhancedMarketResearchReport

app = FastAPI(title="Market Research Read-Only API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Default reports directory configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
REPORTS_DIR = PROJECT_ROOT / "sample_reports"

repo = ReportRepository(str(REPORTS_DIR))

@app.get("/health")
def health_check() -> Dict[str, str]:
    return {
        "status": "ok",
        "service": "market-research-report-api"
    }

@app.get("/reports", response_model=List[str])
def list_reports() -> List[str]:
    try:
        return repo.list_reports()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/reports/latest", response_model=MarketResearchReport)
def get_latest_report() -> MarketResearchReport:
    try:
        return repo.get_latest_report()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError:
        raise HTTPException(status_code=422, detail="Report schema validation failed.")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error.")

@app.get("/reports/{report_id}", response_model=MarketResearchReport)
def get_report(report_id: str) -> MarketResearchReport:
    try:
        return repo.get_report(report_id)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError:
        raise HTTPException(status_code=422, detail="Report schema validation failed.")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error.")

# --- AI Macro-Enhanced Report Endpoints ---

@app.get("/ai-macro-reports", response_model=List[str])
def list_ai_macro_reports() -> List[str]:
    """Return list of available AI macro-enhanced report files."""
    try:
        return repo.list_ai_macro_reports()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ai-macro-reports/latest", response_model=MacroEnhancedMarketResearchReport)
def get_latest_ai_macro_report() -> MacroEnhancedMarketResearchReport:
    """Return latest AI macro-enhanced report JSON."""
    try:
        return repo.get_latest_ai_macro_report()
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError as e:
        # Provide more detail for AI reports if validation fails
        raise HTTPException(status_code=422, detail=f"AI Report schema validation failed: {str(e)}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error.")

@app.get("/ai-macro-reports/{report_id}", response_model=MacroEnhancedMarketResearchReport)
def get_ai_macro_report(report_id: str) -> MacroEnhancedMarketResearchReport:
    """Return specific AI macro-enhanced report."""
    try:
        return repo.get_ai_macro_report(report_id)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=f"AI Report schema validation failed: {str(e)}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error.")
