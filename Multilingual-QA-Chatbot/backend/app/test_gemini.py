
from services.faq_retriever import search_faq
from services.gemini_service import generate_response


# Test question in Marathi
question = "तुम्ही होम डिलिव्हरी देता का?"

# Retrieve relevant FAQ
faqs = search_faq(
    user_query=question,
    website_id="bakery_001",
    top_k=2
)

# Generate response in Marathi
answer = generate_response(
    user_question=question,
    retrieved_faqs=faqs,
    language_code="mr"
)

print("\nUser question:", question)
print("\nChatbot response:", answer)
