from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.models.dbSetup import get_db, FeedbackRecord
from typing import Optional

router = APIRouter()

class FeedbackRequest(BaseModel):
    chat_id: int
    rating: str # 'up' or 'down'
    comment: Optional[str] = None

from backend.routes.auth import get_current_user

@router.post("/feedback")
def submit_feedback(
    request: FeedbackRequest, 
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    if request.rating not in ["up", "down"]:
        raise HTTPException(status_code=400, detail="Rating must be 'up' or 'down'")
    
    feedback = FeedbackRecord(
        chat_id=request.chat_id,
        rating=request.rating,
        comment=request.comment
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    return {"status": "success", "message": "Feedback submitted successfully"}
