
import joblib
from pathlib import Path


# Find the project root directory
BASE_DIR = Path(__file__).resolve().parents[3]

# Location of the trained model
MODEL_PATH = BASE_DIR / "models" / "intent_classifier.joblib"


# Load the trained model once
print("Loading intent classification model...")

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Trained model not found: {MODEL_PATH}"
    )

intent_model = joblib.load(MODEL_PATH)

print("Intent classification model loaded successfully!")


def predict_intent(user_message):
    """
    Predict the intent of a user's message.
    """

    if not user_message or not user_message.strip():
        return "unknown"

    predicted_intent = intent_model.predict(
        [user_message]
    )[0]

    return predicted_intent


# Test the service independently
if __name__ == "__main__":

    test_messages = [
        "Hello, how are you?",
        "नमस्ते",
        "मला तुमचा फोन नंबर हवा आहे",
        "आज तुम्ही किती वाजता उघडता?",
        "நன்றி",
        "మీతో మాట్లాడాలి",
        "See you tomorrow",
        "मुझे ग्राहक सहायता चाहिए"
    ]

    print("\nTesting intent classification service...")

    for message in test_messages:

        intent = predict_intent(message)

        print("\nUser message:", message)
        print("Predicted intent:", intent)
