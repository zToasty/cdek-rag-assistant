from app.rag.retriever import RetrievedChunk
from app.rag.splitter import TextChunk
from app.prompts.templates import build_rag_prompt


def test_build_rag_prompt_contains_question_country_and_sources() -> None:
    chunk = TextChunk(
        chunk_id="general_info.txt:0",
        file="general_info.txt",
        text="Для участия необходимо заполнить анкету и приложить резюме.",
        country=None,
    )

    retrieved_chunk = RetrievedChunk(
        chunk=chunk,
        score=0.9,
    )

    prompt = build_rag_prompt(
        question="Какие документы нужны?",
        country="germany",
        retrieved_chunks=[retrieved_chunk],
    )

    assert "Германия" in prompt
    assert "Какие документы нужны?" in prompt
    assert "general_info.txt" in prompt
    assert "заполнить анкету" in prompt
    assert "Не выдумывай факты" in prompt