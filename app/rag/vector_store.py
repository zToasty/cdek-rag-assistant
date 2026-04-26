from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import chromadb

from app.domain import Country
from app.rag.splitter import TextChunk


@dataclass(frozen=True)
class VectorSearchResult:
    chunk: TextChunk
    score: float


class ChromaVectorStore:
    def __init__(
        self,
        persist_dir: Path,
        collection_name: str = "internship_rules",
    ) -> None:
        persist_dir.mkdir(parents=True, exist_ok=True)

        self._collection_name = collection_name
        self._client = chromadb.PersistentClient(path=str(persist_dir))
        self._collection = self._client.get_or_create_collection(
            name=self._collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def recreate_collection(self) -> None:
        try:
            self._client.delete_collection(self._collection_name)
        except Exception:
            pass

        self._collection = self._client.get_or_create_collection(
            name=self._collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def count(self) -> int:
        return self._collection.count()

    def upsert_chunks(
        self,
        chunks: list[TextChunk],
        embeddings: list[list[float]],
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must have the same length")

        if not chunks:
            return

        ids = [chunk.chunk_id for chunk in chunks]
        documents = [chunk.text for chunk in chunks]
        metadatas = [
            {
                "file": chunk.file,
                "chunk_id": chunk.chunk_id,
                "country": chunk.country or "common",
            }
            for chunk in chunks
        ]

        self._collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def query(
        self,
        query_embedding: list[float],
        n_results: int,
    ) -> list[VectorSearchResult]:
        if self.count() == 0:
            return []

        result = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.count()),
            include=["documents", "metadatas", "distances"],
        )

        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        search_results: list[VectorSearchResult] = []

        for document, metadata, distance in zip(documents, metadatas, distances):
            metadata = cast(dict[str, Any], metadata)

            raw_country = metadata.get("country")
            country: Country | None

            if raw_country == "germany":
                country = "germany"
            elif raw_country == "france":
                country = "france"
            else:
                country = None

            chunk = TextChunk(
                chunk_id=str(metadata["chunk_id"]),
                file=str(metadata["file"]),
                text=str(document),
                country=country,
            )

            # For cosine space Chroma returns distance = 1 - cosine_similarity.
            score = 1.0 - float(distance)

            search_results.append(
                VectorSearchResult(
                    chunk=chunk,
                    score=score,
                )
            )

        return search_results