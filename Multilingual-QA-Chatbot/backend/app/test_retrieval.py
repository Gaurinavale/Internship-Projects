
from services.faq_retriever import search_faq


test_cases = [
    {
        "question": "Do you provide home delivery?",
        "language": "English"
    },
    {
        "question": "क्या आप होम डिलीवरी करते हैं?",
        "language": "Hindi"
    },
    {
        "question": "तुम्ही होम डिलिव्हरी देता का?",
        "language": "Marathi"
    },
    {
        "question": "வீட்டிற்கு டெலிவரி செய்கிறீர்களா?",
        "language": "Tamil"
    },
    {
        "question": "మీరు ఇంటికి డెలివరీ చేస్తారా?",
        "language": "Telugu"
    }
]


for test in test_cases:

    print("\n" + "=" * 60)
    print("Language:", test["language"])
    print("User question:", test["question"])

    results = search_faq(
        user_query=test["question"],
        website_id="bakery_001",
        top_k=2
    )

    for result in results:
        print("\nRetrieved FAQ:")
        print("Question:", result["question"])
        print("Answer:", result["answer"])
        print(
            "Similarity:",
            round(result["similarity_score"], 3)
        )
