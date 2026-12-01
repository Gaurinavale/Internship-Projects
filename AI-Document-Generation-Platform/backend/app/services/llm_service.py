
import os
import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage
)

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing from the .env file.")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    google_api_key=api_key,
    temperature=0.7,
    max_retries=2
)


# -----------------------------------------
# LIMIT LARGE ANALYSIS DATA
# -----------------------------------------

def limit_analysis_data(data, depth=0):
    """
    Reduce large document analysis data while
    retaining important information.
    """

    if depth > 6:
        return "[Content omitted]"

    if isinstance(data, dict):
        result = {}

        for key, value in data.items():
            result[key] = limit_analysis_data(value, depth + 1)

        return result

    elif isinstance(data, list):
        # Keep a reasonable number of items
        limited_items = data[:40]

        return [
            limit_analysis_data(item, depth + 1)
            for item in limited_items
        ]

    elif isinstance(data, str):
        return data[:2000]

    else:
        return data


# -----------------------------------------
# PREPARE DOCUMENT CONTEXT
# -----------------------------------------

def prepare_document_context(documents):

    summaries = []

    for document in documents:

        filename = document.get("filename", "Unknown file")

        analysis = document.get("analysis") or {}

        if isinstance(analysis, str):
            try:
                analysis = json.loads(analysis)
            except (json.JSONDecodeError, TypeError):
                analysis = {"content": analysis}

        extension = os.path.splitext(filename)[1].lower()

        if extension == ".docx":
            file_type = "Word document"

        elif extension == ".xlsx":
            file_type = "Excel spreadsheet"

        elif extension == ".pptx":
            file_type = "PowerPoint presentation"

        else:
            file_type = "Unknown document type"

        # Keep the actual analysis structure.
        # Do not interpret every document as Excel.
        document_summary = {
            "filename": filename,
            "file_type": file_type,
            "analysis": limit_analysis_data(analysis)
        }

        summaries.append(document_summary)

    return json.dumps(
        summaries,
        ensure_ascii=False,
        default=str,
        indent=2
    )


# -----------------------------------------
# GENERATE AI RESPONSE
# -----------------------------------------

def generate_response(message: str, history: list, documents: list = None):

    document_context = prepare_document_context(documents or [])

    system_prompt = """
You are an AI Document Assistant.

Your task is to answer user questions using the information
extracted from their uploaded documents.

You support three document formats:

1. WORD DOCUMENTS (.docx)
   - Paragraphs and text
   - Headings and styles
   - Tables
   - Headers and footers
   - Images and image information
   - Page layout and margins
   - Font formatting

2. EXCEL SPREADSHEETS (.xlsx)
   - Workbook names
   - Worksheet count and names
   - Cell values
   - Formulas
   - Rows and columns
   - Number formats
   - Cell formatting
   - Merged cells

3. POWERPOINT PRESENTATIONS (.pptx)
   - Slide count and slide numbers
   - Slide titles and text
   - Shapes and positions
   - Images
   - Tables
   - Slide layouts and formatting

IMPORTANT RULES:

1. First identify the uploaded document's file type.
2. Use only the information relevant to that document type.
3. For Word documents, discuss paragraphs, headings, tables
   and formatting. Never describe them as Excel worksheets.
4. For Excel files, discuss worksheets, cells, formulas
   and spreadsheet formatting.
5. For PowerPoint files, discuss slides, shapes, text
   and presentation layouts.
6. Never invent document content, worksheet names,
   cell values, slide titles or formatting details.
7. If information is missing from the extracted analysis,
   clearly explain that it is not available.
8. If multiple documents are uploaded, identify which
   document your answer refers to.
9. Give simple, accurate and helpful answers.
10. Do not claim that you edited a document unless an
    editing operation was actually performed.

UPLOADED DOCUMENT INFORMATION:

""" + document_context

    messages = [
        SystemMessage(content=system_prompt)
    ]

    # Add previous conversation history
    for item in history:

        if item["role"] == "user":
            messages.append(
                HumanMessage(content=item["message"])
            )

        elif item["role"] == "assistant":
            messages.append(
                AIMessage(content=item["message"])
            )

    # Add current user question
    messages.append(
        HumanMessage(content=message)
    )

    response = llm.invoke(messages)

    return response.text
