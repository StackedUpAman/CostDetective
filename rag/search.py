import os
from functools import lru_cache

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    """Load the embedding model once and reuse it across calls."""
    return SentenceTransformer(MODEL_NAME)


def search_incidents(query: str, k: int = 3) -> list[dict]:
    """Return the top-k incident chunks for a query, best match first.

    score is cosine similarity (1 - cosine distance), so higher is better.
    """
    if k <= 0:
        raise ValueError("k must be greater than 0")
    if not query or not query.strip():
        return []

    load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

    embedding = _get_model().encode(query.strip(), normalize_embeddings=True)

    with psycopg.connect(database_url) as conn:
        register_vector(conn)
        conn.execute("SET enable_indexscan = off")
        rows = conn.execute(
            """
            SELECT doc_id, content, embedding <=> %s AS distance
            FROM incident_chunks
            ORDER BY distance
            LIMIT %s
            """,
            (embedding, k),
        ).fetchall()

    return [
        {"doc_id": doc_id, "snippet": content, "score": 1 - float(distance)}
        for doc_id, content, distance in rows
    ]


if __name__ == "__main__":
    for r in search_incidents("NAT Gateway cost spike and ImagePullBackOff"):
        print(r["doc_id"], round(r["score"], 3), r["snippet"][:60].replace("\n", " "))