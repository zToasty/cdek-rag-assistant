# CDEK RAG Assistant

Ассистент по правилам международной стажировки CDEKStart с использованием технологий RAG (Retrieval-Augmented Generation).

## 📋 О проекте

Это чат-бот, который помогает участникам программы международной стажировки CDEKStart получать ответы на вопросы по правилам программы. Бот поддерживает обработку запросов на русском и английском языках и специализируется на информации по стажировкам в **Германии** и **Франции**.


### Технологии

- **Backend**: FastAPI
- **Оркестрация агента**: LangGraph
- **RAG**: semantic retrieval + ChromaDB + Sentence Transformers
- **Embeddings**: Sentence Transformers (multilingual)
- **LLM провайдеры**:
  - Mock (оффлайн режим без API ключей)
  - Ollama (локальные LLM)
  - OpenAI-compatible API
- **Python**: 3.12+

## ⚠️ Ограничения

- История диалога хранится в памяти процесса через LangGraph checkpointer. После перезапуска сервиса история очищается.
- При первом запуске embedding-модель Sentence Transformers может скачиваться из HuggingFace.
- Если модель уже скачана, можно запускать сервис в offline-режиме через `HF_HUB_OFFLINE=1` и `TRANSFORMERS_OFFLINE=1`.
- Качество ответов зависит от выбранного LLM-провайдера. Режим `mock` нужен только для проверки пайплайна.
- OpenRouter/free можно использовать как OpenAI-compatible API, но качество бесплатных моделей может быть нестабильным.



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

#### Пример 1: Неоднозначный вопрос

Если пользователь спрашивает о правилах стажировки, но не указывает страну, бот не делает предположений и задаёт уточняющий вопрос.

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "Какие документы нужны для стажировки?"
  }'
```

**Ответ:**
```json
{
  "answer": "Уточните, пожалуйста, для какой страны вас интересуют правила международной стажировки: Германия или Франция?",
  "sources": [],
  "needs_clarification": true
}
```

#### Пример 2: Уточнение по стране

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "Для Германии"
  }'
```

**Ответ:**
```json
{
  "answer": "Для участия необходимо заполнить анкету на сайте и приложить резюме. Для пребывания в Германии свыше 90 дней требуется виза типа D.",
  "sources": [
    {
      "file": "germany_rules.txt",
      "chunk_id": "germany_rules.txt:0",
      "score": 0.724
    },
    {
      "file": "general_info.txt",
      "chunk_id": "general_info.txt:0",
      "score": 0.4166
    }
  ],
  "needs_clarification": false
}
```

#### Пример 3: Контекстный вопрос в той же сессии

После уточнения страны бот сохраняет контекст сессии. Поэтому короткий вопрос вроде `"А стипендия?"` будет интерпретирован как вопрос о текущей стране.
```bash

curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-1",
    "message": "А стипендия?"
  }'
```

**Пример ответа:**
```json
{
  "answer": "Ставка стипендии в Германии составляет 1200 евро в месяц.",
  "sources": [
    {
      "file": "germany_rules.txt",
      "chunk_id": "germany_rules.txt:0",
      "score": 0.58
    }
  ],
  "needs_clarification": false
}
```

## 🐳 Docker

### Запуск через docker-compose

```bash
# Build и start
docker-compose up --build

# Для запуска в фоне
docker-compose up --build -d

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

## 📁 Структура проекта

```
cdek-rag-assistant/
├── app/
│   ├── api/                  # API endpoints
│   │   └── chat.py               # Chat endpoint
│   ├── config.py             # Конфигурация
│   ├── domain.py             # Доменные типы (страны)
│   ├── graph/                # LangGraph агенты
│   │   ├── nodes.py              # Графические узлы
│   │   ├── state.py              # Состояние графа
│   │   └── builder.py            # Сборщик графа
│   ├── llm/                  # LLM клиенты
│   │   ├── base.py               # LLM протокол
│   │   ├── factory.py            # Фабрика клиентов
│   │   ├── mock_client.py        # Mock клиент
│   │   ├── ollama_client.py      # Ollama клиент
│   │   └── openai_client.py      # OpenAI клиент
│   ├── prompts/              # Промпты
│   │   └── templates.py          # Шаблоны
│   ├── rag/                  # RAG компоненты
│   │   ├── embeddings.py         # Эмбеддинги
│   │   ├── loader.py             # Загрузка документов
│   │   ├── retriever.py          # Retriever
│   │   ├── splitter.py           # Сплиттер документов
│   │   └── vector_store.py       # Векторное хранилище
│   ├── schemas.py            # Pydantic схемы
│   └── main.py               # FastAPI приложение
├── data/                 # Документы базы знаний
│   ├── benefits.txt
│   ├── deadlines.txt
│   ├── general_info.txt
│   ├── germany_rules.txt
│   └── france_rules.txt
├── storage/              # Временные данные
├── tests/                # Тесты
├── Dockerfile            # Dockerfile для API
├── docker-compose.yml    # Docker Compose файл
├── pyproject.toml        # Зависимости
└── README.md             # Документация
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

## ❓ FAQ

### Q: Как переключиться на OpenAI?
**A**: Установите `LLM_PROVIDER=openai` в `.env` и добавьте `OPENAI_API_KEY`.

### Q: Контекст диалога сохраняется после перезапуска сервиса?
**A**: Нет. В текущей версии история диалога хранится в памяти процесса через LangGraph checkpointer. После перезапуска сервиса история очищается.

### Q: Что хранится в папке `storage/`?
**A**: В `storage/` сохраняется локальное векторное хранилище ChromaDB. Если нужно пересоздать индекс, можно удалить эту папку и перезапустить сервис.

### Q: Как добавить новый документ?
**A**: Положите файл `.txt` в `data/` и пересоздайте индексы.

### Q: Как работает детекция страны?
**A**: Бот анализирует запросы по ключевым словам ("Германия", "Франция", "Germany", "France") и запоминает последнюю указанную страну.

### Q: Могу ли я использовать другой LLM?
**A**: Да, если ваш LLM совместим с Ollama API или OpenAI API, используйте соответствующий провайдер.
