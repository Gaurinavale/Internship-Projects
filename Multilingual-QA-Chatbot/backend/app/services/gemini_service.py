
import os
import time

from pathlib import Path
from dotenv import load_dotenv
from google import genai


# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parents[3]

load_dotenv(BASE_DIR / ".env")


# Get Gemini API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your project .env file."
    )


# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.1-flash-lite"


# Supported languages
LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ta": "Tamil",
    "te": "Telugu"
}


def generate_response(
    user_question,
    retrieved_faqs,
    language_code="en",
    conversation_history=None
):
    """
    Generate a multilingual response using FAQ information
    and previous conversation messages.
    """

    language = LANGUAGES.get(language_code, "English")

    if conversation_history is None:
        conversation_history = []

    # Prepare FAQ context
    if retrieved_faqs:
        context = ""

        for faq in retrieved_faqs:
            context += (
                f"Question: {faq['question']}\n"
                f"Answer: {faq['answer']}\n\n"
            )
    else:
        context = "No relevant FAQ information was retrieved."

    # Prepare previous conversation history
    history = ""

    for message in conversation_history:
        role = message["role"]
        content = message["message"]

        if role == "user":
            history += f"User: {content}\n"

        elif role == "assistant":
            history += f"Assistant: {content}\n"

    if not history:
        history = "This is the beginning of the conversation."

    # Prepare Gemini prompt
    prompt = f"""
You are a helpful multilingual website customer support chatbot.

Previous conversation:
{history}

Current user question:
{user_question}

Retrieved website information:
{context}

Instructions:
1. Answer in {language}.
2. Use the previous conversation to understand follow-up questions.
3. Use only the retrieved website information for website facts.
4. You may use conversation history to understand the user's meaning,
   but do not treat previous assistant answers as proof of website policies.
5. Never invent facts, prices, policies, locations, or services.
6. If the available information does not answer the question,
   politely say that you do not have that information.
7. Keep the answer clear and concise, within 2 sentences.
8. Do not mention embeddings, FAISS, or internal systems.

Generate the response:
"""

    # Try Gemini API up to 3 times
    for attempt in range(3):

        try:
            gemini_start = time.time()

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            gemini_time = time.time() - gemini_start

            print(
                "Gemini API time:",
                round(gemini_time, 2),
                "seconds"
            )

            if response.text:
                return response.text.strip()

            return "Sorry, I could not generate a response."

        except Exception as error:

            print(
                f"Gemini API attempt {attempt + 1} failed: {error}"
            )

            if attempt < 2:
                print("Retrying Gemini API in 3 seconds...")
                time.sleep(3)

    return "Gemini is temporarily unavailable. Please try again later."
