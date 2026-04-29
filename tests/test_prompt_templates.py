from app.graph.state import MessageDict
from app.prompts.templates import (
    build_contextualization_prompt,
    build_rag_prompt,
    format_dialogue_history,
)
from app.rag.retriever import RetrievedChunk
from app.rag.splitter import TextChunk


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


def test_format_dialogue_history_returns_stub_for_empty_history() -> None:
    assert format_dialogue_history([]) == "История отсутствует."


def test_format_dialogue_history_formats_recent_messages() -> None:
    messages: list[MessageDict] = [
        {
            "role": "user",
            "content": "Какие документы нужны для Германии?",
        },
        {
            "role": "assistant",
            "content": "Нужны анкета, резюме и виза D.",
        },
    ]

    history = format_dialogue_history(messages)

    assert "Пользователь: Какие документы нужны для Германии?" in history
    assert "Ассистент: Нужны анкета, резюме и виза D." in history


def test_build_contextualization_prompt_contains_history_country_and_message() -> None:
    messages: list[MessageDict] = [
        {
            "role": "user",
            "content": "Какие документы нужны для Германии?",
        },
        {
            "role": "assistant",
            "content": "Нужно заполнить анкету и приложить резюме.",
        },
    ]

    prompt = build_contextualization_prompt(
        user_message="А для Франции?",
        country="france",
        messages=messages,
    )

    assert "переписываешь вопрос пользователя" in prompt
    assert "Какие документы нужны для Германии?" in prompt
    assert "А для Франции?" in prompt
    assert "Франция" in prompt
    assert "Самостоятельный вопрос:" in prompt


def test_build_contextualization_prompt_contains_pending_question() -> None:
    prompt = build_contextualization_prompt(
        user_message="Для Германии",
        country="germany",
        messages=[],
        pending_question="Какие документы нужны?",
    )

    assert "Какие документы нужны?" in prompt
    assert "Для Германии" in prompt
    assert "Германия" in prompt