from app.api.upload import router as upload_router
from fastapi import FastAPI
from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.api.generate import router as generate_router
from fastapi.middleware.cors import CORSMiddleware
# Create FastAPI application
app = FastAPI(
    title="AI Document Generation Platform",
    description="AI-powered chatbot and document generation system",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(chat_router)
app.include_router(upload_router)
app.include_router(documents_router)
app.include_router(generate_router)

# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to AI Document Generation Platform",
        "status": "Backend is running successfully"
    }

# Health check API

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

