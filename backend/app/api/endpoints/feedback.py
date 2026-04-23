from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.face import FeedbackRequest
from app.services.search_service import update_feedback

router = APIRouter()

@router.post("/")
def submit_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
):
    success = update_feedback(db=db, face_event_id=request.face_event_id, is_verified=request.is_verified)
    if not success:
        raise HTTPException(status_code=404, detail="Face event not found")
    return {"message": "Feedback updated successfully"}
