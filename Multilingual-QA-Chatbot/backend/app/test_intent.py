
import joblib
from pathlib import Path


# Load the saved model
BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = BASE_DIR / "models" / "intent_classifier.joblib"

model = joblib.load(MODEL_PATH)


# Test existing general and home delivery intents
test_questions = [
    "Hello, how are you?",
    "नमस्ते",
    "मला तुमचा फोन नंबर हवा आहे",
    "आज तुम्ही किती वाजता उघडता?",
    "நன்றி",
    "మీతో మాట్లాడాలి",
    "See you tomorrow",
    "मुझे ग्राहक सहायता चाहिए",
    "Do you provide home delivery?",
    "क्या आप होम डिलीवरी करते हैं?",
    "तुम्ही होम डिलिव्हरी देता का?",
    "வீட்டிற்கு டெலிவரி செய்கிறீர்களா?",
    "మీరు ఇంటికి డెలివరీ చేస్తారా?"
]


# Test new domain-specific intents
new_test_questions = [

    # Appointment booking
    "How can I book an appointment?",
    "मुझे डॉक्टर से मिलने का समय चाहिए",
    "मला अपॉइंटमेंट बुक करायची आहे",
    "நான் சந்திப்பை முன்பதிவு செய்ய விரும்புகிறேன்",
    "నేను అపాయింట్‌మెంట్ బుక్ చేయాలి",

    # Course information
    "What courses do you offer?",
    "आप कौन से कोर्स प्रदान करते हैं?",
    "तुम्ही कोणते कोर्स देता?",
    "நீங்கள் என்ன படிப்புகளை வழங்குகிறீர்கள்?",
    "మీరు ఏ కోర్సులను అందిస్తున్నారు?",

    # Return policy
    "What is your return policy?",
    "क्या मैं उत्पाद वापस कर सकता हूँ?",
    "तुमचे रिटर्न धोरण काय आहे?",
    "உங்கள் திரும்பப்பெறும் கொள்கை என்ன?",
    "మీ రిటర్న్ పాలసీ ఏమిటి?",

    # Available sizes
    "What sizes are available?",
    "आपके पास कौन से साइज़ उपलब्ध हैं?",
    "तुमच्याकडे कोणते साइज उपलब्ध आहेत?",
    "என்ன அளவுகள் கிடைக்கின்றன?",
    "ఏ సైజులు అందుబాటులో ఉన్నాయి?",

    # Customized cake
    "Can I order a customized cake?",
    "क्या आप कस्टमाइज्ड केक बनाते हैं?",
    "तुम्ही कस्टमाइज्ड केक बनवता का?",
    "தனிப்பயன் கேக் தயாரிப்பீர்களா?",
    "మీరు కస్టమైజ్డ్ కేక్ తయారు చేస్తారా?"
]


# Combine all test questions
all_questions = test_questions + new_test_questions


# Predict intent for each question
print("\nTesting Intent Classification Model")

for question in all_questions:

    predicted_intent = model.predict([question])[0]

    print("\nUser:", question)
    print("Predicted intent:", predicted_intent)
