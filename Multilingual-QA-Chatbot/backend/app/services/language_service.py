
from langdetect import detect, DetectorFactory, LangDetectException

# Make language detection more consistent
DetectorFactory.seed = 0


# Supported languages
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ta": "Tamil",
    "te": "Telugu"
}


def detect_language(user_message):
    """
    Detect the language of a user's message.
    Returns language code and language name.
    """

    if not user_message or not user_message.strip():
        return {
            "language_code": "en",
            "language_name": "English"
        }

    try:
        language_code = detect(user_message)

        if language_code not in SUPPORTED_LANGUAGES:
            language_code = "en"

    except LangDetectException:
        language_code = "en"

    return {
        "language_code": language_code,
        "language_name": SUPPORTED_LANGUAGES[language_code]
    }


if __name__ == "__main__":

    test_messages = [
        "Hello, how are you?",
        "नमस्ते, आप कैसे हैं?",
        "तुम्ही कसे आहात?",
        "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
        "నమస్కారం, మీరు ఎలా ఉన్నారు?"
    ]

    for message in test_messages:

        result = detect_language(message)

        print("\nUser message:", message)
        print("Detected language:", result["language_name"])
        print("Language code:", result["language_code"])
