import os
import glob
from datetime import datetime
from app.services.chroma_service import ChromaService
from app.core.config import settings

def chunk_text(text: str, chunk_size: int, chunk_overlap: int):
    """Simple character-based overlapping text chunker."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - chunk_overlap
    return chunks

def ingest_documents():
    print("Starting document ingestion...")
    chroma = ChromaService()
    docs_dir = os.path.join(os.path.dirname(__file__), "documents")

    if not os.path.exists(docs_dir):
        print(f"Documents directory {docs_dir} not found.")
        return

    md_files = glob.glob(os.path.join(docs_dir, "*.md"))
    if not md_files:
        print("No markdown documents found.")
        return

    print(f"Found {len(md_files)} documents to ingest.")

    total_chunks = 0
    for file_path in md_files:
        filename = os.path.basename(file_path)
        print(f"Processing {filename}...")

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        chunks = chunk_text(content, settings.RAG_CHUNK_SIZE, settings.RAG_CHUNK_OVERLAP)

        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            # Deterministic ID for idempotency (e.g., machine_safety.md_0)
            chunk_id = f"{filename}_{i}"

            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({
                "document_name": filename,
                "document_type": "markdown",
                "source_path": file_path,
                "chunk_index": i,
                "created_at": datetime.utcnow().isoformat()
            })

        if chunks:
            chroma.add_documents(ids, documents, metadatas)
            total_chunks += len(chunks)
            print(f"  -> Added {len(chunks)} chunks.")

    print(f"Ingestion complete. Total chunks stored: {total_chunks}")
    print(f"Total chunks in DB: {chroma.get_collection_count()}")

if __name__ == "__main__":
    ingest_documents()
