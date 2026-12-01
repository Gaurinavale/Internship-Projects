
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routers.chat import router as chat_router
from backend.app.routers.feedback import router as feedback_router

from backend.app.database import Base, engine
from backend.app.models import Conversation, ChatMessage, Feedback


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Universal Multilingual QA Chatbot",
    description="A multilingual AI chatbot for different websites.",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register API routes
app.include_router(
    chat_router,
    prefix="/api",
    tags=["Chat"]
)

app.include_router(
    feedback_router,
    prefix="/api",
    tags=["Feedback"]
)


@app.get("/")
def home():
    return {
        "message": "Universal Multilingual QA Chatbot API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
