import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from app.domain import Country
from app.rag.embeddings import SentenceTransformerEmbeddings
from app.rag.loader import load_text_documents
from app.rag.splitter import TextChunk, split_documents
from app.rag.vector_store import ChromaVectorStore


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: TextChunk
    score: float


class Retriever(Protocol):
    def retrieve(
        self,
        query: str,
        country: Country,
        top_k: int = 4,
    ) -> list[RetrievedChunk]:
        ...


STOPWORDS = {
    # Russian
    "и",
    "в",
    "во",
    "на",
    "по",
    "для",
    "что",
    "как",
    "какие",
    "какой",
    "какая",
    "какое",
    "какую",
    "стажировки",
    "стажировка",
    "программа",
    "а",
    "же",
    "ли",
    "или",
    "это",
    "есть",
    # English
    "the",
    "a",
    "an",
    "to",
    "of",
    "for",
    "in",
    "is",
    "are",
    "what",
    "which",
    "and",
    "or",
}


def tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Zа-яА-ЯёЁ0-9]+", text.lower())
    return {
        token
        for token in tokens
        if token not in STOPWORDS and len(token) > 1
    }


class SimpleRetriever:
    """
    Baseline keyword-based retriever.

    It is kept mostly for lightweight unit tests and as a fallback example.
    The production path uses VectorRetriever.
    """

    def __init__(self, chunks: list[TextChunk]) -> None:
        self._chunks = chunks

    @classmethod
    def from_data_dir(cls, data_dir: Path) -> "SimpleRetriever":
        documents = load_text_documents(data_dir)
        chunks = split_documents(documents)
        return cls(chunks)

    def retrieve(
        self,
        query: str,
        country: Country,
        top_k: int = 4,
    ) -> list[RetrievedChunk]:
        if top_k <= 0:
            return []

        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        scored_chunks: list[RetrievedChunk] = []

        for chunk in self._chunks:
            if chunk.country is not None and chunk.country != country:
                continue

            chunk_tokens = tokenize(chunk.text)

            if not chunk_tokens:
                continue

            matched_tokens = query_tokens & chunk_tokens

            if not matched_tokens:
                continue

            score = len(matched_tokens) / len(query_tokens)

            scored_chunks.append(
                RetrievedChunk(
                    chunk=chunk,
                    score=score,
                )
            )

        return sorted(
            scored_chunks,
            key=lambda item: item.score,
            reverse=True,
        )[:top_k]


class VectorRetriever:
    """
    Semantic retriever based on sentence-transformers embeddings and ChromaDB.

    Country-specific documents are filtered after vector search:
    - common documents are available for all countries;
    - germany_rules.txt is available only for Germany;
    - france_rules.txt is available only for France.
    """

    def __init__(
        self,
        vector_store: ChromaVectorStore,
        embeddings: SentenceTransformerEmbeddings,
    ) -> None:
        self._vector_store = vector_store
        self._embeddings = embeddings

    @classmethod
    def from_data_dir(
        cls,
        data_dir: Path,
        persist_dir: Path,
        embedding_model_name: str,
        rebuild_index: bool = True,
    ) -> "VectorRetriever":
        documents = load_text_documents(data_dir)
        chunks = split_documents(documents)

        embeddings = SentenceTransformerEmbeddings(embedding_model_name)
        vector_store = ChromaVectorStore(persist_dir=persist_dir)

        if rebuild_index:
            vector_store.recreate_collection()

        chunk_embeddings = embeddings.embed_documents(
            [chunk.text for chunk in chunks]
        )
        vector_store.upsert_chunks(chunks, chunk_embeddings)

        return cls(
            vector_store=vector_store,
            embeddings=embeddings,
        )

    def retrieve(
        self,
        query: str,
        country: Country,
        top_k: int = 4,
    ) -> list[RetrievedChunk]:
        if top_k <= 0:
            return []

        query_embedding = self._embeddings.embed_query(query)

        # The dataset contains only 5 short documents, so we can safely fetch
        # all candidates and then apply country filtering in Python.
        candidates = self._vector_store.query(
            query_embedding=query_embedding,
            n_results=max(top_k * 3, 5),
        )

        filtered_candidates = [
            candidate
            for candidate in candidates
            if candidate.chunk.country is None or candidate.chunk.country == country
        ]

        return [
            RetrievedChunk(
                chunk=candidate.chunk,
                score=candidate.score,
            )
            for candidate in filtered_candidates[:top_k]
        ]