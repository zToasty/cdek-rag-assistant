from pathlib import Path

from app.rag.loader import TextDocument
from app.rag.retriever import SimpleRetriever, tokenize
from app.rag.splitter import split_documents


def test_tokenize_removes_stopwords() -> None:
    tokens = tokenize("Какие документы нужны для стажировки в Германии?")

    assert "какие" not in tokens
    assert "для" not in tokens
    assert "документы" in tokens
    assert "германии" in tokens


def test_retriever_returns_country_specific_and_common_chunks() -> None:
    documents = [
        TextDocument(
            filename="general_info.txt",
            path=Path("data/general_info.txt"),
            content="Для участия необходимо заполнить анкету и приложить резюме.",
            country=None,
        ),
        TextDocument(
            filename="germany_rules.txt",
            path=Path("data/germany_rules.txt"),
            content="Для Германии требуется медицинская страховка.",
            country="germany",
        ),
        TextDocument(
            filename="france_rules.txt",
            path=Path("data/france_rules.txt"),
            content="Для Франции требуется подтверждение проживания.",
            country="france",
        ),
    ]

    retriever = SimpleRetriever(split_documents(documents))

    results = retriever.retrieve(
        query="Какие требования для Германии и страховка?",
        country="germany",
        top_k=5,
    )

    assert results
    assert all(result.chunk.country in {None, "germany"} for result in results)
    assert all(result.chunk.country != "france" for result in results)


def test_retriever_does_not_return_other_country_chunks() -> None:
    documents = [
        TextDocument(
            filename="germany_rules.txt",
            path=Path("data/germany_rules.txt"),
            content="Германия требует страховку.",
            country="germany",
        ),
        TextDocument(
            filename="france_rules.txt",
            path=Path("data/france_rules.txt"),
            content="Франция требует подтверждение проживания.",
            country="france",
        ),
    ]

    retriever = SimpleRetriever(split_documents(documents))

    results = retriever.retrieve(
        query="страховка Германия",
        country="germany",
        top_k=5,
    )

    assert results
    assert all(result.chunk.country != "france" for result in results)


def test_retriever_respects_top_k() -> None:
    documents = [
        TextDocument(
            filename="doc_1.txt",
            path=Path("data/doc_1.txt"),
            content="анкета резюме тестирование",
            country=None,
        ),
        TextDocument(
            filename="doc_2.txt",
            path=Path("data/doc_2.txt"),
            content="анкета резюме",
            country=None,
        ),
        TextDocument(
            filename="doc_3.txt",
            path=Path("data/doc_3.txt"),
            content="анкета",
            country=None,
        ),
    ]

    retriever = SimpleRetriever(split_documents(documents))

    results = retriever.retrieve(
        query="анкета резюме тестирование",
        country="germany",
        top_k=2,
    )

    assert len(results) == 2
    assert results[0].chunk.file == "doc_1.txt"