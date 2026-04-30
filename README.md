# CDEK RAG Assistant

Ассистент по правилам международной стажировки CDEKStart с использованием технологий RAG (Retrieval-Augmented Generation).

## 📋 О проекте

Это чат-бот, который помогает участникам программы международной стажировки CDEKStart получать ответы на вопросы по правилам программы. Бот поддерживает обработку запросов на русском и английском языках и специализируется на информации по стажировкам в **Германии** и **Франции**.


### Технологии

- **Backend**: FastAPI
- **RAG-фреймворк**: LangGraph
- **Векторная хранилище**: ChromaDB
- **Embeddings**: Sentence Transformers (multilingual)
- **LLM провайдеры**:
  - Mock (оффлайн режим без API ключей)
  - Ollama (локальные LLM)
  - OpenAI-compatible API
- **Python**: 3.12+

## 🚀 Быстрый старт

### Предварительные требования

- Python 3.12 или выше
- Git
- (Опционально) Ollama для локального LLM или API ключ OpenAI

### Установка

```bash
# Клонирование репозитория
git clone https://github.com/zToasty/cdek-rag-assistant
cd cdek-rag-assistant
```

### Установка (Docker)

```bash
docker-compose up -d --build
```

## 📝 Конфигурация

### Файл `.env`

Создайте файл `.env` в корневой директории проекта:

```env
# Настройки приложения
APP_NAME=CDEK LangGraph RAG Agent
APP_VERSION=0.1.0

# Путь к данным
DATA_DIR=data
STORAGE_DIR=storage

# Провайдер LLM: mock, ollama, openai
LLM_PROVIDER=mock

# Настройки Ollama (для локальных LLM)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3.5:9b

# Настройки OpenAI
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini

# Модель эмбеддингов
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

# Порог релевантности retriever (0.0 - 1.0)
RETRIEVAL_MIN_SCORE=0.05
```

### Режимы работы

| Режим | LLM_PROVIDER | Описание |
|-------|-------------|----------|
| **Mock** | `mock` | Оффлайн режим без API ключей. Идеально для разработки и тестирования |
| **Ollama** | `ollama` | Использование локальных моделей через Ollama |
| **OpenAI** | `openai` | Использование API OpenAI или совместимых провайдеров |

## 🎯 База знаний

Проект включает следующие документы:

- `general_info.txt` — общая информация о программе
- `benefits.txt` — льготы и преимущества
- `deadlines.txt` — сроки подачи документов
- `germany_rules.txt` — правила для Германии
- `france_rules.txt` — правила для Франции

Эти документы автоматически загружаются в векторное хранилище при запуске сервиса.

## 🌐 API

### Endpoints

#### POST `/chat`

Основной endpoint для чата.

**Request:**

```json
{
  "session_id": "unique-session-id",
  "message": "Текст вопроса на русском или английском"
}
```

**Параметры:**

- `session_id` (string, default: "default"): уникальный идентификатор сессии для сохранения контекста диалога. Формат: альфанумерические символы, точки, тире. Макс. длина: 64 символа.
- `message` (string, max: 4000 chars): сообщение пользователя

**Response:**

```json
{
  "answer": "Ответ ассистента",
  "sources": [
    {
      "file": "germany_rules.txt",
      "chunk_id": "germany_rules.txt:0",
      "score": 0.9234
    }
  ],
  "needs_clarification": false
}
```

**Параметры ответа:**

- `answer` (string): текст ответа от ассистента
- `sources` (array): массив источников, из которых был получен ответ
- `needs_clarification` (boolean): флаг, требующий уточнения страны

### Примеры использования

#### Пример 1: Простой вопрос

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "Сколько длится стажировка?"
  }'
```

**Ответ:**
```json
{
  "answer": "Программа международной стажировки CdeKStart открыта для студентов последних курсов. Отбор проходит в два этапа: тестирование и собеседование.",
  "sources": [],
  "needs_clarification": false
}
```

#### Пример 2: Уточнение по стране

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "Какие документы нужны для стажировки?"
  }'
```

**Ответ (если страна не определена):**
```json
{
  "answer": "Уточните, пожалуйста, для какой страны вас интересуют правила международной стажировки: Германия или Франция?",
  "sources": [],
  "needs_clarification": true
}
```

#### Пример 3: Диалог с уточнением

```bash
# Первый запрос
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "Какие документы нужны для стажировки?"
  }'

# Уточнение страны
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "Для Германии"
  }'

# Второй вопрос по той же теме
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "А стипендия?"
  }'
```

## 🐳 Docker

### Запуск через docker-compose

```bash
# Build и start
docker-compose up -d --build

# Проверка работы
docker-compose ps

# Логирование
docker-compose logs -f api
```

### Остановка

```bash
docker-compose down
```

### Пересборка после изменений в коде

```bash
docker-compose down
docker-compose up -d --build
```

### Пересоздание индекса (если база знаний не загружается)

```bash
docker-compose down -v
docker-compose up -d --build
```

## 🧪 Тестирование

### Unit-тесты

```bash
source .venv/bin/activate
pytest
```

### TDD

Запуск тестов с подробным отчётом:

```bash
pytest -v --tb=short
```

## 📁 Структура проекта

```
cdek-rag-assistant/
├── app/
│   ├── api/          # API endpoints
│   │   └── chat.py   # Chat endpoint
│   ├── config.py     # Конфигурация
│   ├── domain.py     # Доменные типы (страны)
│   ├── graph/        # LangGraph агенты
│   │   ├── nodes.py  # Графические узлы
│   │   ├── state.py  # Состояние графа
│   │   └── builder.py# Сборщик графа
│   ├── llm/          # LLM клиенты
│   │   ├── base.py       # ЛЛЛ протокол
│   │   ├── factory.py    # Фабрика клиентов
│   │   ├── mock_client.py# Mock клиент
│   │   ├── ollama_client.py # Ollama клиент
│   │   └── openai_client.py # OpenAI клиент
│   ├── prompts/      # Промпты
│   │   └── templates.py # Шаблоны
│   ├── rag/          # RAG компоненты
│   │   ├── embeddings.py # Эмбеддинги
│   │   ├── loader.py    # Загрузка документов
│   │   ├── retriever.py # Retriever
│   │   ├── splitter.py  # Сплаттер документов
│   │   └── vector_store.py # Векторное хранилище
│   ├── schemas.py    # Pydantic схемы
│   └── main.py       # FastAPI приложение
├── data/             # Документы базы знаний
│   ├── benefits.txt
│   ├── deadlines.txt
│   ├── general_info.txt
│   ├── germany_rules.txt
│   └── france_rules.txt
├── storage/          # Временные данные
├── tests/            # Тесты
├── Dockerfile        # Dockerfile для API
├── docker-compose.yml
├── pyproject.toml    # Зависимости
└── README.md         # Документация
```

## 🎮 Работа с диалоговым контекстом

### Сессии

Каждая сессия хранит историю сообщений (максимум 6 последних) и поддерживает контекстный диалог:

- Уникальный `session_id` для каждого диалога
- Автоматическое запоминание последней темы
- Поддержка "коротких" вопросов ("А стипендия?", "А налог?")
- Смена стран в диалоге

### Пример сессии

```bash
# Начало диалога
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-abc-123",
    "message": "Работаю стажером во Франции, подскажи, есть ли жилье?"
  }'

# Ответ
# ...

# Вопрос о налоге
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-abc-123",
    "message": "А налог?"
  }'

# Ассистент запомнит контекст и ответит о налоге на стипендию во Франции
```

## 🔧 Разработка

### Добавление нового документа

```bash
# Пример: создание нового документа
echo "Новая информация..." > data/new_rules.txt

# Пересоздание индекса
docker-compose down
docker-compose up -d --build
```

### Логирование

Логирование настроено по умолчанию на уровне INFO:

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
```

### Hot-reloading

Разработчикам рекомендуется использовать:

```bash
uvicorn app.main:app --reload --port 8000
```

## 🤝 Вклад в проект

1. Fork репозиторий
2. Создайте `feature-branch`
3. Commit изменения с понятными сообщениями
4. Push к ветке
5. Создайте Pull Request

## 📚 Лицензия

Этот проект открыт для вклада и использования.

## 🐛 Отладка

### Проверка загрузки базы знаний

```bash
# Проверка количества chunk'ов в хранилище
python -c "from app.rag.loader import load_text_documents; docs = load_text_documents(Path('data')); print(f'Загружено документов: {len(docs)}')"
```

### Оффлайн режим

Для отладки без внешних зависимостей используйте `LLM_PROVIDER=mock`.

### Диагностика проблем с RAG

```bash
# Проверка подключения хранилища
docker-compose exec api python -c "from app.rag.vector_store import ChromaVectorStore; print(ChromaVectorStore.from_data_dir(...))"
```

## ❓ FAQ

### Q: Как переключиться на OpenAI?
**A**: Установите `LLM_PROVIDER=openai` в `.env` и добавьте `OPENAI_API_KEY`.

### Q: Bазовая информация не сохраняется?
**A**: Убедитесь, что папка `storage` существует и имеет права на запись.

### Q: Как добавить новый документ?
**A**: Положите файл `.txt` в `data/` и пересоздайте индексы.

### Q: Как работает детекция страны?
**A**: Бот анализирует запросы по ключевым словам ("Германия", "Франция", "Germany", "France") и запоминает последнюю указанную страну.

### Q: Могу ли я использовать другой LLM?
**A**: Да, если ваш LLM совместим с Ollama API или OpenAI API, используйте соответствующий провайдер.

## 📊 Метрики производительности

При использовании Mock LLM:
- Задержка: ~10-50ms
- QPS: ~1000+

При использовании Ollama/GPT:
- Задержка: ~2-5s (зависит от модели)
- QPS: ~0.1-0.5

## 📜 Примечания

- Модели эмбеддингов загружаются при первом запуске
- Хранилище векторов сохраняется в папке `storage/chroma`
- При изменении данных в `data/` требуется пересоздание индекса

## 📞 Контакты

При возникновении вопросов или проблем, пожалуйста, создайте issue или PR.
