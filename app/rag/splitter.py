from dataclasses import dataclass

from app.domain import Country
from app.rag.loader import TextDocument


@dataclass(frozen=True)
class TextChunk:
    chunk_id: str
    file: str
    text: str
    country: Country | None = None


def split_documents(documents: list[TextDocument]) -> list[TextChunk]:
    chunks: list[TextChunk] = []

    for document in documents:
        chunks.append(
            TextChunk(
                chunk_id=f"{document.filename}:0",
                file=document.filename,
                text=document.content,
                country=document.country,
            )
        )

    return chunks