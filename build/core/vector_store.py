"""
Vector store for the RAG pipeline.

IMPORTANT FIX vs the original version:
The original implementation always wrote to the same on-disk Chroma
collection ("meeting_transcript"). That meant analyzing a second video
would mix its chunks with the first video's chunks in the same collection,
silently corrupting RAG answers, and also left video transcripts persisted
to disk indefinitely (a privacy/security concern).

This version builds a fresh, uniquely-named, in-memory Chroma collection
for every call to build_vector_store(), so each analysis session is fully
isolated and nothing is written to disk by default.
"""

import uuid
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

EMBEDDING_MODEL = "all-MiniLM-L6-v2"

_embeddings = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """Cache the embedding model so it's only loaded once per process."""
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
        )
    return _embeddings


def build_vector_store(transcript: str) -> Chroma:
    """Build a fresh, isolated, in-memory vector store for one transcript."""
    if not transcript or not transcript.strip():
        raise ValueError("Cannot build a vector store from an empty transcript.")

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(transcript)

    if not chunks:
        raise ValueError("Transcript produced no chunks to index.")

    docs = [
        Document(page_content=chunk, metadata={"chunk_index": i})
        for i, chunk in enumerate(chunks)
    ]

    embeddings = get_embeddings()

    # Unique collection per session -> no cross-contamination between runs,
    # and nothing is persisted to disk (persist_directory intentionally omitted).
    collection_name = f"session_{uuid.uuid4().hex}"

    vector_store = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name=collection_name,
    )

    return vector_store


def get_retriever(vector_store: Chroma, k: int = 4):
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k},
    )
