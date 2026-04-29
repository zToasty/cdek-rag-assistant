from app.domain import Country, get_country_display_name
from app.graph.state import MessageDict
from app.rag.retriever import RetrievedChunk


SYSTEM_INSTRUCTIONS = """
Ты ассистент по правилам международной стажировки CdekStart.

Правила:
1. Отвечай только на основе переданного контекста.
2. Не выдумывай факты.
3. Если в контексте нет ответа, скажи: "В базе знаний нет информации для ответа на этот вопрос".
4. Если вопрос относится к конкретной стране, используй правила только выбранной страны и общие документы.
5. Отвечай кратко и по делу.
6. Не пересказывай все источники подряд — отвечай только на вопрос пользователя.
7. Если вопрос про документы, не рассказывай про ставку, налог, график и льготы, если пользователь об этом не спрашивает.
""".strip()


CONTEXTUALIZATION_INSTRUCTIONS = """
Ты переписываешь вопрос пользователя в самостоятельный вопрос для поиска по базе знаний.

Правила:
1. Не отвечай на вопрос.
2. Не добавляй факты от себя.
3. Используй историю диалога только для восстановления пропущенного смысла.
4. Если текущий вопрос уже самодостаточный, верни его без изменений.
5. Если выбрана страна, включи её в самостоятельный вопрос.
6. Если текущий вопрос только меняет страну, сохрани тему предыдущего самостоятельного вопроса и измени только страну.
7. Если текущий вопрос задаёт новую тему коротко, например "А налог?", "А сроки?", "А стипендия?", "А график?", используй новую тему из текущего вопроса и текущую выбранную страну.
8. Не подменяй новую тему темой предыдущего вопроса.
9. Верни только итоговый самостоятельный вопрос без пояснений.

Примеры:
- Предыдущий самостоятельный вопрос: "Какие документы нужны для стажировки во Франции?"
  Текущий вопрос: "А налог?"
  Выбранная страна: Франция
  Самостоятельный вопрос: "Какой налог на стипендию во Франции?"

- Предыдущий самостоятельный вопрос: "Какой налог на стипендию во Франции?"
  Текущий вопрос: "А для Германии?"
  Выбранная страна: Германия
  Самостоятельный вопрос: "Какой налог на стипендию в Германии?"

- Предыдущий самостоятельный вопрос: "Какие документы нужны для стажировки в Германии?"
  Текущий вопрос: "А для Франции?"
  Выбранная страна: Франция
  Самостоятельный вопрос: "Какие документы нужны для стажировки во Франции?"
""".strip()


def format_dialogue_history(messages: list[MessageDict], max_messages: int = 6) -> str:
    if not messages:
        return "История отсутствует."

    recent_messages = messages[-max_messages:]

    lines: list[str] = []

    for message in recent_messages:
        role = "Пользователь" if message["role"] == "user" else "Ассистент"
        lines.append(f"{role}: {message['content']}")

    return "\n".join(lines)


def build_contextualization_prompt(
    user_message: str,
    country: Country,
    messages: list[MessageDict],
    pending_question: str | None = None,
    last_standalone_question: str | None = None,
) -> str:
    country_name = get_country_display_name(country)
    history = format_dialogue_history(messages)

    pending_question_block = (
        pending_question
        if pending_question is not None
        else "Нет ожидающего уточнения."
    )

    last_standalone_question_block = (
        last_standalone_question
        if last_standalone_question is not None
        else "Нет предыдущего самостоятельного вопроса."
    )

    return f"""
{CONTEXTUALIZATION_INSTRUCTIONS}

История диалога:
{history}

Ожидающий уточнения вопрос:
{pending_question_block}

Предыдущий самостоятельный вопрос:
{last_standalone_question_block}

Выбранная страна:
{country_name}

Текущий вопрос пользователя:
{user_message}

Самостоятельный вопрос:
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