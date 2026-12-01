
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Conversation, Feedback


router = APIRouter()


class FeedbackRequest(BaseModel):
    session_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    message: str
    feedback_id: int


@router.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
):

    try:
        # Check whether the conversation exists
        conversation = db.query(Conversation).filter(
            Conversation.session_id == request.session_id
        ).first()

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation session not found."
            )

        # Create feedback record
        feedback = Feedback(
            session_id=request.session_id,
            rating=request.rating,
            comment=request.comment
        )

        db.add(feedback)
        db.commit()
        db.refresh(feedback)

        return FeedbackResponse(
            message="Feedback submitted successfully!",
            feedback_id=feedback.id
        )

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()
        print("Feedback API error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to submit feedback."
        )
