import re
from dataclasses import dataclass
from pathlib import Path

from app.domain import Country
from app.rag.loader import load_text_documents
from app.rag.splitter import TextChunk, split_documents


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: TextChunk
    score: float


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
    "нужны",
    "нужен",
    "нужно",
    "нужна",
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