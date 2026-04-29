from app.rag.retriever import VectorRetriever
from app.rag.splitter import TextChunk
from app.rag.vector_store import VectorSearchResult


class FakeEmbeddings:
    def embed_query(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3]


class FakeVectorStore:
    def __init__(self, results: list[VectorSearchResult]) -> None:
        self.results = results
        self.last_query_embedding: list[float] | None = None
        self.last_n_results: int | None = None

    def query(
        self,
        query_embedding: list[float],
        n_results: int,
    ) -> list[VectorSearchResult]:
        self.last_query_embedding = query_embedding
        self.last_n_results = n_results
        return self.results


def make_result(
    file: str,
    text: str,
    score: float,
    country: str | None = None,
) -> VectorSearchResult:
    return VectorSearchResult(
        chunk=TextChunk(
            chunk_id=f"{file}:0",
            file=file,
            text=text,
            country=country,  # type: ignore[arg-type]
        ),
        score=score,
    )


def test_vector_retriever_returns_country_specific_and_common_chunks() -> None:
    vector_store = FakeVectorStore(
        results=[
            make_result(
                file="france_rules.txt",
                text="Правила для Франции.",
                country="france",
                score=0.9,
            ),
            make_result(
                file="germany_rules.txt",
                text="Правила для Германии.",
                country="germany",
                score=0.8,
            ),
            make_result(
                file="general_info.txt",
                text="Общая информация о программе.",
                country=None,
                score=0.7,
            ),
        ]
    )

    retriever = VectorRetriever(
        vector_store=vector_store,  # type: ignore[arg-type]
        embeddings=FakeEmbeddings(),  # type: ignore[arg-type]
        min_score=0.05,
    )

    results = retriever.retrieve(
        query="Какие документы нужны для Германии?",
        country="germany",
        top_k=5,
    )

    assert results
    assert all(result.chunk.country in {None, "germany"} for result in results)
    assert all(result.chunk.country != "france" for result in results)


def test_vector_retriever_filters_by_min_score() -> None:
    vector_store = FakeVectorStore(
        results=[
            make_result(
                file="germany_rules.txt",
                text="Правила для Германии.",
                country="germany",
                score=0.8,
            ),
            make_result(
                file="general_info.txt",
                text="Общая информация.",
                country=None,
                score=0.04,
            ),
            make_result(
                file="benefits.txt",
                text="Преимущества программы.",
                country=None,
                score=-0.1,
            ),
        ]
    )

    retriever = VectorRetriever(
        vector_store=vector_store,  # type: ignore[arg-type]
        embeddings=FakeEmbeddings(),  # type: ignore[arg-type]
        min_score=0.05,
    )

    results = retriever.retrieve(
        query="Налог для Германии",
        country="germany",
        top_k=5,
    )

    assert len(results) == 1
    assert results[0].chunk.file == "germany_rules.txt"


def test_vector_retriever_respects_top_k_after_filtering() -> None:
    vector_store = FakeVectorStore(
        results=[
            make_result("doc_1.txt", "Первый документ.", 0.9, None),
            make_result("doc_2.txt", "Второй документ.", 0.8, None),
            make_result("doc_3.txt", "Третий документ.", 0.7, None),
        ]
    )

    retriever = VectorRetriever(
        vector_store=vector_store,  # type: ignore[arg-type]
        embeddings=FakeEmbeddings(),  # type: ignore[arg-type]
        min_score=0.05,
    )

    results = retriever.retrieve(
        query="любой вопрос",
        country="germany",
        top_k=2,
    )

    assert len(results) == 2
    assert results[0].chunk.file == "doc_1.txt"
    assert results[1].chunk.file == "doc_2.txt"


def test_vector_retriever_returns_empty_list_when_top_k_is_zero() -> None:
    vector_store = FakeVectorStore(
        results=[
            make_result("general_info.txt", "Общая информация.", 0.8, None),
        ]
    )

    retriever = VectorRetriever(
        vector_store=vector_store,  # type: ignore[arg-type]
        embeddings=FakeEmbeddings(),  # type: ignore[arg-type]
        min_score=0.05,
    )

    results = retriever.retrieve(
        query="любой вопрос",
        country="germany",
        top_k=0,
    )

    assert results == []