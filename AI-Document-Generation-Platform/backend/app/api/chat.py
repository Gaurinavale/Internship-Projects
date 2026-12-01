
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg
import os

from dotenv import load_dotenv

from app.services.session_service import (
    create_session,
    add_message,
    get_session_history
)

from app.workflows.chat_workflow import chat_workflow

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

router = APIRouter()


class ChatRequest(BaseModel):
    session_id: str
    message: str


def get_uploaded_documents(session_id: str):

    with psycopg.connect(DATABASE_URL) as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT original_filename, analysis
                FROM uploaded_documents
                WHERE session_id = %s
                ORDER BY id DESC
                """,
                (session_id,)
            )

            rows = cursor.fetchall()

            return [
                {
                    "filename": row[0],
                    "analysis": row[1]
                }
                for row in rows
            ]


@router.post("/chat")
def chat(request: ChatRequest):

    try:

        create_session(request.session_id)

        history = get_session_history(request.session_id)

        documents = get_uploaded_documents(request.session_id)

        add_message(
            request.session_id,
            "user",
            request.message
        )

        result = chat_workflow.invoke({
            "message": request.message,
            "history": history,
            "response": "",
            "documents": documents
        })

        ai_response = result["response"]

        add_message(
            request.session_id,
            "assistant",
            ai_response
        )

        history = get_session_history(request.session_id)

        return {
            "session_id": request.session_id,
            "conversation": history,
            "ai_response": ai_response,
            "documents_used": len(documents),
            "status": "success"
        }

    except Exception as e:

        print("Chat Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/sessions")
def get_all_sessions():

    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        s.session_id,
                        COALESCE(m.message, 'New Chat') AS title,
                        s.updated_at
                    FROM (
                        SELECT
                            session_id,
                            MAX(created_at) AS updated_at
                        FROM chat_messages
                        GROUP BY session_id
                    ) s
                    LEFT JOIN LATERAL (
                        SELECT message
                        FROM chat_messages
                        WHERE session_id = s.session_id
                        AND role = 'user'
                        ORDER BY id
                        LIMIT 1
                    ) m ON TRUE
                    ORDER BY s.updated_at DESC
                """)

                rows = cursor.fetchall()

                return {
                    "sessions": [
                        {
                            "session_id": row[0],
                            "title": row[1][:40],
                            "last_updated": str(row[2])
                        }
                        for row in rows
                    ]
                }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}")
def get_chat_session(session_id: str):

    try:
        history = get_session_history(session_id)

        return {
            "session_id": session_id,
            "conversation": history
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
