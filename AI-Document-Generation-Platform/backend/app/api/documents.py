
from fastapi import APIRouter, HTTPException
import os
import psycopg

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

router = APIRouter()


@router.get("/documents/{session_id}")
def get_documents(session_id: str):

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT
                        id,
                        original_filename,
                        saved_filename,
                        file_type,
                        analysis,
                        created_at
                    FROM uploaded_documents
                    WHERE session_id = %s
                    ORDER BY id DESC
                    """,
                    (session_id,)
                )

                rows = cursor.fetchall()

                documents = []

                for row in rows:

                    documents.append({
                        "id": row[0],
                        "original_filename": row[1],
                        "saved_filename": row[2],
                        "file_type": row[3],
                        "analysis": row[4],
                        "created_at": str(row[5])
                    })

                return {
                    "session_id": session_id,
                    "total_documents": len(documents),
                    "documents": documents
                }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
