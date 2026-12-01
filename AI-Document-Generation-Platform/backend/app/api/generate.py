
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import psycopg

from dotenv import load_dotenv

from app.services.excel_editing import edit_excel_file
from app.services.word_editing import edit_word_file
from app.services.powerpoint_editing import edit_powerpoint_file

from app.services.document_generation import (
    generate_docx,
    generate_xlsx,
    generate_pptx
)

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

router = APIRouter()


# ---------------------------------
# DOCUMENT GENERATION
# ---------------------------------

class GenerateRequest(BaseModel):
    content: str


@router.post("/generate/{file_type}")
def generate_document(file_type: str, request: GenerateRequest):

    try:

        if file_type == "docx":
            file_path = generate_docx(request.content)

        elif file_type == "xlsx":
            file_path = generate_xlsx(request.content)

        elif file_type == "pptx":
            file_path = generate_pptx(request.content)

        else:
            raise HTTPException(
                status_code=400,
                detail="Supported formats are docx, xlsx and pptx."
            )

        return FileResponse(
            path=file_path,
            filename=os.path.basename(file_path),
            media_type="application/octet-stream"
        )

    except HTTPException:
        raise

    except Exception as e:

        print("Document Generation Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ---------------------------------
# EXCEL EDITING
# ---------------------------------

class EditExcelRequest(BaseModel):
    session_id: str
    instruction: str


@router.post("/edit/excel")
def edit_excel(request: EditExcelRequest):

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT saved_filename
                    FROM uploaded_documents
                    WHERE session_id = %s
                    AND file_type = '.xlsx'
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (request.session_id,)
                )

                result = cursor.fetchone()

        if not result:
            raise HTTPException(
                status_code=404,
                detail="No Excel file found in this chat."
            )

        file_path = os.path.join("uploads", result[0])

        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404,
                detail="Uploaded Excel file not found."
            )

        output_path = edit_excel_file(
            file_path,
            request.instruction
        )

        return FileResponse(
            path=output_path,
            filename="edited_sales_report.xlsx",
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

    except HTTPException:
        raise

    except Exception as e:

        print("Excel Editing Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ---------------------------------
# WORD DOCUMENT EDITING
# ---------------------------------

class EditWordRequest(BaseModel):
    session_id: str
    instruction: str


@router.post("/edit/word")
def edit_word(request: EditWordRequest):

    try:

        # Find the latest uploaded Word document in this chat
        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT saved_filename
                    FROM uploaded_documents
                    WHERE session_id = %s
                    AND file_type = '.docx'
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (request.session_id,)
                )

                result = cursor.fetchone()

        if not result:
            raise HTTPException(
                status_code=404,
                detail="No Word document found in this chat."
            )

        file_path = os.path.join("uploads", result[0])

        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404,
                detail="Uploaded Word document not found."
            )

        # Edit the uploaded Word document
        output_path = edit_word_file(
            file_path,
            request.instruction
        )

        return FileResponse(
            path=output_path,
            filename="edited_document.docx",
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            )
        )

    except HTTPException:
        raise

    except Exception as e:

        print("Word Editing Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ---------------------------------
# POWERPOINT EDITING
# ---------------------------------

class EditPowerPointRequest(BaseModel):
    session_id: str
    instruction: str


@router.post("/edit/powerpoint")
def edit_powerpoint(request: EditPowerPointRequest):

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT saved_filename
                    FROM uploaded_documents
                    WHERE session_id = %s
                    AND file_type = '.pptx'
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (request.session_id,)
                )

                result = cursor.fetchone()

        if not result:
            raise HTTPException(
                status_code=404,
                detail="No PowerPoint file found in this chat."
            )

        file_path = os.path.join("uploads", result[0])

        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404,
                detail="Uploaded PowerPoint file not found."
            )

        output_path = edit_powerpoint_file(
            file_path,
            request.instruction
        )

        return FileResponse(
            path=output_path,
            filename="edited_presentation.pptx",
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "presentationml.presentation"
            )
        )

    except HTTPException:
        raise

    except Exception as e:

        print("PowerPoint Editing Error:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
