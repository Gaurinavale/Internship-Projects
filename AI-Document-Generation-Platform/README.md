# AI Document Generation Platform

An AI-powered chatbot that helps users upload, analyze, generate, and edit Word, Excel, and PowerPoint documents through natural language instructions.

## Features

- Session-wise chatbot with conversation history.
- Upload and analyze DOCX, XLSX, and PPTX files.
- Generate Word, Excel, and PowerPoint documents.
- Edit existing documents using natural language instructions.
- Word analysis including text, formatting, tables, images, headers, footers, and page settings.
- Excel analysis including worksheets, formulas, cell formatting, charts, images, and page settings.
- PowerPoint analysis including slides, shapes, text, tables, images, and slide layouts.
- LangGraph-based chatbot workflow.
- React frontend and FastAPI backend.
- PostgreSQL database for session and document information.

## Technology Stack

**Frontend:** React, Vite, JavaScript, CSS

**Backend:** Python, FastAPI

**AI and Workflow:** Gemini API, LangGraph

**Database:** PostgreSQL

**Document Processing:**
- python-docx
- python-pptx
- openpyxl

## Project Structure

```text
AI-Document-Generation-Platform/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── services/
│   │   └── workflows/
│   │
│   ├── uploads/
│   ├── generated_documents/
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── index.html
│
├── README.md
└── .gitignore
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-Document-Generation-Platform
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file inside the backend directory.

Add your configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=your_postgresql_database_url
```

Use your own credentials. Never commit the `.env` file.

### 4. Run Backend

```bash
uvicorn main:app --reload
```

Backend API:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 5. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

## How to Use

1. Open the application.
2. Create a chat session.
3. Upload a Word, Excel, or PowerPoint document.
4. Ask questions about the uploaded document.
5. Request document edits using natural language.
6. Generate new documents through the chatbot.
7. Download the generated or edited files.

## Current Project Status

The proof of concept has been tested for:
- Document uploads and analysis.
- Word, Excel, and PowerPoint generation.
- Basic document editing.
- Session-wise and multi-turn chat.
- Backend API and frontend operation.

## Future Improvements

- Advanced formatting preservation.
- Pinecone-based document retrieval and RAG.
- Web research with source citations.
- More independent AI agents and validation steps.
- Advanced document template and layout analysis.
- Production deployment and security improvements.

## Author

Gauri Navale

AI/ML Developer | Information Technology Engineering
