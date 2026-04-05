from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import csv
import os

from backend.utils.csv_logger import CSV_FILE
from backend.models.dbSetup import get_db, FeedbackRecord, ChatRecord
from sqlalchemy.orm import Session
from fastapi import Depends

router = APIRouter()

from backend.routes.auth import get_current_user

@router.get("/metrics")
def get_metrics(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """Returns simple statistics about the RAG queries: total sum, avg ms compute time, and success rate."""
    
    # Base query counts from DB instead of CSV for consistency with feedback
    total_queries = db.query(ChatRecord).count()
    
    # Average response time from CSV (existing logic)
    total_time = 0.0
    csv_queries = 0
    if os.path.exists(CSV_FILE):
        try:
            with open(CSV_FILE, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    csv_queries += 1
                    total_time += float(row.get("response_time_ms", 0.0))
        except Exception:
            pass

    avg_time = round(total_time / csv_queries, 2) if csv_queries > 0 else 0.0
    
    # Success Rate from Feedback
    total_feedback = db.query(FeedbackRecord).count()
    up_votes = db.query(FeedbackRecord).filter(FeedbackRecord.rating == "up").count()
    
    success_rate = round((up_votes / total_feedback) * 100, 1) if total_feedback > 0 else 0.0
    
    return {
        "total_queries": total_queries,
        "average_response_time_ms": avg_time,
        "success_rate": success_rate,
        "total_feedback": total_feedback
    }

@router.get("/metrics/export")
def export_metrics_csv():
    """Forces direct browser-compatible download of the raw chat log CSV."""
    if not os.path.exists(CSV_FILE):
        raise HTTPException(status_code=404, detail="No logs found yet.")
    return FileResponse(path=CSV_FILE, filename="chat_history.csv", media_type="text/csv")
