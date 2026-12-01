
import time
import uuid

from typing import Optional

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import Conversation, ChatMessage

from backend.app.services.language_service import detect_language
from backend.app.services.intent_classifier import predict_intent
from backend.app.services.faq_retriever import search_faq
from backend.app.services.gemini_service import generate_response


router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    website_id: str
    language: Optional[str] = None
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    language: str
    intent: str
    session_id: str


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    try:
        start_time = time.time()

        # Validate user message
        if not request.message.strip():
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        # Generate a session ID for a new conversation
        session_id = request.session_id or str(uuid.uuid4())

        # Find existing conversation
        conversation = db.query(Conversation).filter(
            Conversation.session_id == session_id
        ).first()

        if conversation is None:

            if request.session_id:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation session not found."
                )

            conversation = Conversation(
                session_id=session_id,
                website_id=request.website_id
            )

            db.add(conversation)
            db.commit()

        elif conversation.website_id != request.website_id:

            raise HTTPException(
                status_code=400,
                detail="Session does not belong to this website."
            )

        # Retrieve previous conversation messages
        previous_messages = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.id.desc()).limit(10).all()

        previous_messages.reverse()

        conversation_history = [
            {
                "role": message.role,
                "message": message.message
            }
            for message in previous_messages
        ]

        # Detect or use selected language
        if request.language:
            language_code = request.language
        else:
            detected = detect_language(request.message)
            language_code = detected["language_code"]

        supported_languages = ["en", "hi", "mr", "ta", "te"]

        if language_code not in supported_languages:
            raise HTTPException(
                status_code=400,
                detail="Unsupported language."
            )

        # Identify user intent
        intent = predict_intent(request.message)

        # Save user message
        user_message = ChatMessage(
            session_id=session_id,
            role="user",
            message=request.message
        )

        db.add(user_message)
        db.commit()

        # Retrieve relevant FAQs
        faqs = search_faq(
            user_query=request.message,
            website_id=request.website_id,
            top_k=3
        )

        # Generate response using Gemini
        answer = generate_response(
            user_question=request.message,
            retrieved_faqs=faqs,
            language_code=language_code,
            conversation_history=conversation_history
        )

        # Save chatbot response
        bot_message = ChatMessage(
            session_id=session_id,
            role="assistant",
            message=answer
        )

        db.add(bot_message)
        db.commit()

        print(
            "Total response time:",
            round(time.time() - start_time, 2),
            "seconds"
        )

        return ChatResponse(
            answer=answer,
            language=language_code,
            intent=intent,
            session_id=session_id
        )

    except HTTPException:
        db.rollback()
        raise

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        db.rollback()
        print("Chat API error:", error)

        raise HTTPException(
            status_code=500,
            detail="Something went wrong. Please try again."
        )
