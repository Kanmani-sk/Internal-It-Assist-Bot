from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.models.dbSetup import get_db, ChatRecord

from backend.routes.auth import get_current_user

router = APIRouter()

@router.get("/history")
def get_user_chat_history(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    """Extracts chat queries and outputs chronologically from local SQLite for current user."""
    records = db.query(ChatRecord).filter(ChatRecord.username == current_user).order_by(ChatRecord.timestamp.desc()).all()
    
    history_arr = []
    for r in records:
        history_arr.append({
            "id": r.id,
            "query": r.query,
            "answer": r.response,
            "confidence_score": r.confidence_score,
            "timestamp": r.timestamp.isoformat()
        })
        
    return {"status": "success", "history": history_arr}
