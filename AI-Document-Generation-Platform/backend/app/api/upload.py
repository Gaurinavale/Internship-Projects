
import os
import uuid
import json
import psycopg

from dotenv import load_dotenv
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.document_analysis import analyze_docx
from app.services.pptx_analysis import analyze_pptx
from app.services.xlsx_analysis import analyze_xlsx


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

router = APIRouter()

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = [".docx", ".pptx", ".xlsx"]


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    session_id: str = "default_session"
):

    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only DOCX, PPTX, and XLSX files are allowed."
        )

    unique_filename = str(uuid.uuid4()) + file_extension

    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    try:

        content = await file.read()

        with open(file_path, "wb") as buffer:
            buffer.write(content)

        if file_extension == ".docx":
            analysis = analyze_docx(file_path)

        elif file_extension == ".pptx":
            analysis = analyze_pptx(file_path)

        else:
            analysis = analyze_xlsx(file_path)

        # Save document details and analysis in PostgreSQL
        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    INSERT INTO uploaded_documents
                    (session_id, original_filename, saved_filename, file_type, analysis)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        session_id,
                        file.filename,
                        unique_filename,
                        file_extension,
                        json.dumps(analysis)
                    )
                )

        return {
            "message": "Document uploaded and analyzed successfully",
            "original_filename": file.filename,
            "saved_filename": unique_filename,
            "file_type": file_extension,
            "analysis": analysis,
            "status": "success"
        }

    except Exception as e:

        print("Document Upload Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
