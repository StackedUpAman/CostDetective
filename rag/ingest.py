import os
import re
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
INCIDENTS_DIR = Path("data/incidents")


def extract_title_and_doc_id(text: str, path: Path) -> tuple[str, str]:
    """Extract the document title from the first H1 heading and a normalized doc_id."""
    title = path.stem
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            break

    match = re.search(r"SCN-\d+", f"{path.stem} {title}", re.IGNORECASE)
    doc_id = match.group(0).upper() if match else path.stem
    return title, doc_id


def chunk_markdown(text: str, title: str) -> list[str]:
    """Split a Markdown runbook into section chunks (by '## ' headings)."""
    sections = re.split(r"\n(?=##\s+)", text.strip())
    chunks = []
    for section in sections:
        cleaned = section.strip()
        if not cleaned:
            continue
        # Skip a standalone top-level title block if there are other sections.
        if cleaned.startswith("# ") and "\n" not in cleaned and len(sections) > 1:
            continue
        chunks.append(f"{title}\n\n{cleaned}" if not cleaned.startswith("# ") else cleaned)

    if not chunks and text.strip():
        chunks.append(text.strip())
    return chunks


def ingest_runbooks(incidents_dir: Path = INCIDENTS_DIR) -> None:
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

    files = sorted(incidents_dir.glob("*.md"))
    if not files:
        print(f"No markdown runbooks found in {incidents_dir}")
        return

    model = SentenceTransformer(MODEL_NAME)

    docs = []
    all_chunks = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        title, doc_id = extract_title_and_doc_id(text, path)
        chunks = chunk_markdown(text, title)
        docs.append((doc_id, path.as_posix(), title, chunks))
        all_chunks.extend(chunks)

    # Batch-encode all chunks in one call for speed.
    embeddings = model.encode(all_chunks, normalize_embeddings=True)

    with psycopg.connect(database_url) as conn:
        register_vector(conn)
        offset = 0
        for doc_id, source, title, chunks in docs:
            doc_embeddings = embeddings[offset : offset + len(chunks)]
            offset += len(chunks)

            with conn.transaction():
                existing = {
                    row[0]
                    for row in conn.execute(
                        "SELECT content FROM incident_chunks WHERE doc_id = %s",
                        (doc_id,),
                    ).fetchall()
                }
                new_contents = set(chunks)

                if existing and existing != new_contents:
                    conn.execute(
                        "DELETE FROM incident_chunks WHERE doc_id = %s",
                        (doc_id,),
                    )

                rows = [
                    (doc_id, source, title, content, emb.tolist())
                    for content, emb in zip(chunks, doc_embeddings)
                ]
                with conn.cursor() as cur:
                    cur.executemany(
                        """
                        INSERT INTO incident_chunks (doc_id, source, title, content, embedding)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (doc_id, content) DO NOTHING
                        """,
                        rows,
                    )

            print(f"Ingested {len(chunks)} chunks for {doc_id} ({source})")


if __name__ == "__main__":
    ingest_runbooks()
