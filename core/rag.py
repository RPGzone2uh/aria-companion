"""
core/rag.py
Retrieval-Augmented Generation — your personal knowledge base.
Feed it your documents, notes, PDFs, and it can answer questions from them.
Uses ChromaDB which runs fully offline.
"""

import os
import hashlib
from pathlib import Path
from config import VECTOR_DIR, RAG_COLLECTION, RAG_CHUNK_SIZE, RAG_CHUNK_OVERLAP, MAX_RAG_RESULTS

try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    print("[RAG] ChromaDB not installed. Run: pip install chromadb")


def _get_client():
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(VECTOR_DIR))


def _get_collection():
    client = _get_client()
    # Uses a lightweight local embedding model (no internet needed)
    ef = embedding_functions.DefaultEmbeddingFunction()
    return client.get_or_create_collection(
        name=RAG_COLLECTION,
        embedding_function=ef,
    )


def _chunk_text(text: str) -> list[str]:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + RAG_CHUNK_SIZE
        chunks.append(text[start:end])
        start += RAG_CHUNK_SIZE - RAG_CHUNK_OVERLAP
    return chunks


def add_document(text: str, source_name: str):
    """
    Add a text document to the knowledge base.
    Automatically chunks it and creates embeddings.
    """
    if not CHROMA_AVAILABLE:
        return

    collection = _get_collection()
    chunks = _chunk_text(text)

    ids, docs, metas = [], [], []
    for i, chunk in enumerate(chunks):
        doc_id = hashlib.md5(f"{source_name}_{i}".encode()).hexdigest()
        ids.append(doc_id)
        docs.append(chunk)
        metas.append({"source": source_name, "chunk": i})

    collection.upsert(ids=ids, documents=docs, metadatas=metas)
    print(f"[RAG] Added {len(chunks)} chunks from '{source_name}'")


def add_file(file_path: str):
    """Load a .txt or .md file and add it to the knowledge base."""
    path = Path(file_path)
    if not path.exists():
        print(f"[RAG] File not found: {file_path}")
        return
    text = path.read_text(encoding="utf-8", errors="ignore")
    add_document(text, source_name=path.name)


def query(question: str, n_results: int = MAX_RAG_RESULTS) -> str:
    """
    Search the knowledge base and return relevant chunks as a string.
    Returns empty string if nothing relevant found.
    """
    if not CHROMA_AVAILABLE:
        return ""

    try:
        collection = _get_collection()
        count = collection.count()
        if count == 0:
            return ""

        results = collection.query(
            query_texts=[question],
            n_results=min(n_results, count),
        )
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]

        if not docs:
            return ""

        lines = []
        for doc, meta in zip(docs, metas):
            source = meta.get("source", "unknown")
            lines.append(f"[From: {source}]\n{doc.strip()}")
        return "\n\n".join(lines)

    except Exception as e:
        print(f"[RAG] Query error: {e}")
        return ""


def list_sources():
    """Print all document sources currently in the knowledge base."""
    if not CHROMA_AVAILABLE:
        return
    collection = _get_collection()
    results = collection.get(include=["metadatas"])
    sources = set(m.get("source", "?") for m in results["metadatas"])
    print(f"[RAG] {len(sources)} sources: {', '.join(sources) or 'none'}")
