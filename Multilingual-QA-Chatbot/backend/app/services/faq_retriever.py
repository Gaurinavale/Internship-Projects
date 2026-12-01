
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# Find the main project folder
BASE_DIR = Path(__file__).resolve().parents[3]

# Dataset and index locations
DATASET_PATH = BASE_DIR / "dataset" / "multilingual_faqs.json"
INDEX_DIR = BASE_DIR / "models" / "faiss_indexes"

INDEX_DIR.mkdir(parents=True, exist_ok=True)

# Multilingual embedding model
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

print("Loading multilingual embedding model...")

embedding_model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)

print("Embedding model loaded successfully!")


def load_knowledge_base():
    """Load FAQ data from JSON."""

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["websites"]


def build_faiss_indexes():
    """Create a separate FAISS index for each website."""

    websites = load_knowledge_base()

    for website in websites:

        website_id = website["website_id"]
        faqs = website["faqs"]

        questions = [
            faq["question"] for faq in faqs
        ]

        embeddings = embedding_model.encode(
            questions,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        dimension = embeddings.shape[1]

        # Inner product on normalized vectors gives cosine similarity
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)

        # Save FAISS index
        index_path = INDEX_DIR / f"{website_id}.index"
        faiss.write_index(index, str(index_path))

        # Save matching FAQ information
        metadata_path = INDEX_DIR / f"{website_id}.json"

        with open(metadata_path, "w", encoding="utf-8") as file:
            json.dump(
                faqs,
                file,
                ensure_ascii=False,
                indent=4
            )

        print(f"FAISS index created for: {website_id}")

    print("\nAll website indexes created successfully!")


def search_faq(user_query, website_id, top_k=3):
    """Retrieve the most relevant FAQs for a user question."""

    index_path = INDEX_DIR / f"{website_id}.index"
    metadata_path = INDEX_DIR / f"{website_id}.json"

    if not index_path.exists() or not metadata_path.exists():
        raise ValueError(f"Unknown website ID: {website_id}")

    index = faiss.read_index(str(index_path))

    with open(metadata_path, "r", encoding="utf-8") as file:
        faqs = json.load(file)

    query_embedding = embedding_model.encode(
        [user_query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    scores, indices = index.search(
        query_embedding,
        min(top_k, len(faqs))
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({
            "id": faqs[idx]["id"],
            "question": faqs[idx]["question"],
            "answer": faqs[idx]["answer"],
            "similarity_score": float(score)
        })

    return results


if __name__ == "__main__":
    print("\nBuilding website FAQ indexes...")
    build_faiss_indexes()
