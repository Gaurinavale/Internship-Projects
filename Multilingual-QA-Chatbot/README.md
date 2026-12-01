# Universal Multilingual NLP-Based Website QA Chatbot

A multilingual AI-powered chatbot designed to integrate with different websites and provide context-aware customer support in five languages: English, Hindi, Marathi, Tamil, and Telugu.

## Project Overview

This project provides a reusable chatbot solution for different website domains, including medical clinics, educational institutions, clothing stores, and bakeries.

Users can select their preferred language, ask questions naturally, receive answers based on website-specific FAQs, continue conversations, and submit feedback.

## Key Features

- Supports five languages: English, Hindi, Marathi, Tamil, and Telugu.
- Website-specific FAQ knowledge bases.
- Machine learning-based intent classification.
- Multilingual semantic search using FAISS.
- AI-generated answers using Google Gemini.
- Conversation history and session management.
- User feedback collection.
- Responsive chatbot interface.
- Embeddable chatbot widget for website integration.
- REST APIs built with FastAPI.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Intent Classification | TF-IDF, LinearSVC |
| Multilingual Embeddings | Sentence Transformers |
| Vector Search | FAISS |
| Response Generation | Google Gemini API |
| Language Detection | langdetect |
| Database | SQLite, SQLAlchemy |
| Model Storage | Joblib |

## Project Architecture

1. User selects a website and preferred language.
2. User submits a natural-language question.
3. The backend identifies the language and predicts the user's intent.
4. The multilingual embedding model converts the question into a vector.
5. FAISS retrieves relevant FAQs from the selected website's knowledge base.
6. Gemini generates a response using the retrieved FAQ information and conversation context.
7. The response is returned to the frontend in the selected language.
8. Conversation messages and user feedback are stored in SQLite.

## Supported Website Domains

- Medical clinic
- Educational institution
- Clothing store
- Bakery

The current FAQ data is sample demonstration content. Website owners can replace it with their own FAQs and website-specific information.

## Supported Languages

- English
- Hindi
- Marathi
- Tamil
- Telugu

## Project Structure

```text
Multilingual-QA-Chatbot/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── routers/
│       │   ├── chat.py
│       │   └── feedback.py
│       ├── services/
│       │   ├── faq_retriever.py
│       │   ├── intent_classifier.py
│       │   ├── language_service.py
│       │   └── gemini_service.py
│       └── train_intent.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   ├── widget.js
│   └── demo.html
│
├── dataset/
│   ├── multilingual_faqs.json
│   └── intent_training.csv
│
├── models/
│   ├── intent_classifier.joblib
│   └── faiss_indexes/
│
├── docs/
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Multilingual-QA-Chatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Do not upload this file to GitHub.

### 5. Start the backend

Run from the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend address:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the frontend

Open the `frontend` folder in VS Code and use the Live Server extension to open `index.html`.

### 7. Test the embeddable widget

Open `demo.html` using Live Server. The floating chatbot button should appear on the page.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/api/chat` | Send a chatbot message |
| POST | `/api/feedback` | Submit user feedback |

## Machine Learning Approach

### Intent Classification

A TF-IDF vectorizer with character-level n-grams and a LinearSVC classifier is used to identify user intent.

### Multilingual FAQ Retrieval

The `paraphrase-multilingual-MiniLM-L12-v2` embedding model converts questions into multilingual vector representations. FAISS performs similarity search to retrieve relevant FAQs.

### Response Generation

Google Gemini generates natural-language answers using the retrieved FAQ content, selected language, and conversation context.

## Future Enhancements

- Support additional Indian languages.
- Add admin interface for managing website FAQs.
- Improve follow-up question retrieval.
- Add more domain-specific datasets.
- Deploy the backend and frontend publicly.
- Add analytics for chatbot usage and feedback.

## Author
Gauri Navale
Developed as a multilingual NLP and AI chatbot project.
