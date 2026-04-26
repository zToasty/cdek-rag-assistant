from app.domain import Country, get_country_display_name
from app.rag.retriever import RetrievedChunk


SYSTEM_INSTRUCTIONS = """
Ты ассистент по правилам международной стажировки CdekStart.

Правила:
1. Отвечай только на основе переданного контекста.
2. Не выдумывай факты.
3. Если в контексте нет ответа, скажи: "В базе знаний нет информации для ответа на этот вопрос".
4. Если вопрос относится к конкретной стране, используй правила только выбранной страны и общие документы.
5. Отвечай кратко и по делу.
""".strip()


def build_rag_prompt(
    question: str,
    country: Country,
    retrieved_chunks: list[RetrievedChunk],
) -> str:
    country_name = get_country_display_name(country)

    context_parts: list[str] = []

    for index, item in enumerate(retrieved_chunks, start=1):
        context_parts.append(
            "\n".join(
                [
                    f"[Источник {index}]",
                    f"Файл: {item.chunk.file}",
                    f"Chunk ID: {item.chunk.chunk_id}",
                    f"Текст: {item.chunk.text}",
                ]
            )
        )

    context = "\n\n".join(context_parts)

    return f"""
{SYSTEM_INSTRUCTIONS}

Выбранная страна: {country_name}

Контекст базы знаний:
{context}

Вопрос пользователя:
{question}

Ответ:
""".strip()