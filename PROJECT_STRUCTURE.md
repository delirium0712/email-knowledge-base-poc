# Project Structure

```
llama-index-test/
│
├── 📋 Documentation
│   ├── README.md                    # Main documentation and overview
│   ├── QUICK_START.md              # 5-minute quick start guide
│   ├── USAGE_GUIDE.md              # Detailed usage instructions
│   ├── PROJECT_SUMMARY.md          # Architecture and design decisions
│   └── PROJECT_STRUCTURE.md        # This file
│
├── ⚙️ Configuration
│   ├── .env                        # Environment variables
│   ├── .gitignore                  # Git ignore rules
│   ├── requirements.txt            # Python dependencies
│   ├── docker-compose.yml          # Milvus stack definition
│   └── setup.sh                    # Automated setup script
│
├── 🏗️ Application (app/)
│   │
│   ├── __init__.py
│   ├── main.py                     # FastAPI application entry point
│   ├── config.py                   # Configuration management
│   │
│   ├── 📡 API Layer (app/api/)
│   │   ├── __init__.py
│   │   ├── emails.py               # Email CRUD endpoints
│   │   └── query.py                # Query endpoints
│   │
│   ├── 📊 Models (app/models/)
│   │   ├── __init__.py
│   │   ├── schemas.py              # Pydantic models (Email, Query, Response)
│   │   └── mock_data.py            # Microsoft Outlook mock data generator
│   │
│   ├── 🔧 Services (app/services/)
│   │   ├── __init__.py
│   │   ├── email_processor.py      # Email → LlamaIndex Documents
│   │   ├── document_parser.py      # Parse PDF, DOCX, XLSX, images
│   │   ├── vector_store.py         # Milvus CRUD operations
│   │   └── query_engine.py         # RAG query engine with filtering
│   │
│   └── 🛠️ Utilities (app/utils/)
│       ├── __init__.py
│       ├── embeddings.py           # Embedding model initialization
│       └── logging_config.py       # Structured logging
│
└── 🧪 Tests & Demos (tests/)
    ├── demo_scenarios.py           # Full demo script (8 scenarios)
    ├── test_mock_data.py           # Test mock data generation
    ├── generate_mock_attachments.py # Generate sample PDFs, DOCX, XLSX
    └── mock_attachments/           # Generated sample files (created on run)
        ├── *.pdf
        ├── *.docx
        └── *.xlsx
```

---

## 📁 File Descriptions

### Documentation Files

| File | Purpose | Audience |
|------|---------|----------|
| `README.md` | Main overview, features, setup | Everyone |
| `QUICK_START.md` | 5-minute quick start | New users |
| `USAGE_GUIDE.md` | Detailed API usage and examples | Developers |
| `PROJECT_SUMMARY.md` | Architecture, design decisions | Technical reviewers |
| `PROJECT_STRUCTURE.md` | This file - project layout | Developers |

### Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Environment variables (Milvus, LLM, embedding config) |
| `requirements.txt` | Python package dependencies |
| `docker-compose.yml` | Milvus, etcd, MinIO stack definition |
| `setup.sh` | Automated setup script (installs everything) |
| `.gitignore` | Git ignore patterns |

### Application Files

#### Core Application

| File | Lines | Purpose |
|------|-------|---------|
| `app/main.py` | ~120 | FastAPI app, startup/shutdown, routes |
| `app/config.py` | ~40 | Settings and configuration management |

#### API Layer (`app/api/`)

| File | Lines | Purpose |
|------|-------|---------|
| `emails.py` | ~180 | Email CRUD endpoints (index, update, delete, batch) |
| `query.py` | ~90 | Query endpoints (general, summarize, action items) |

#### Models (`app/models/`)

| File | Lines | Purpose |
|------|-------|---------|
| `schemas.py` | ~200 | Pydantic models for API requests/responses |
| `mock_data.py` | ~380 | Generate realistic Outlook email mock data |

#### Services (`app/services/`)

| File | Lines | Purpose |
|------|-------|---------|
| `email_processor.py` | ~200 | Convert emails to LlamaIndex Documents |
| `document_parser.py` | ~150 | Parse PDF, DOCX, XLSX, images (OCR) |
| `vector_store.py` | ~280 | Milvus CRUD operations (incremental) |
| `query_engine.py` | ~220 | RAG queries with metadata filtering |

#### Utilities (`app/utils/`)

| File | Lines | Purpose |
|------|-------|---------|
| `embeddings.py` | ~50 | Initialize and cache embedding model |
| `logging_config.py` | ~80 | Structured logging with metrics |

### Test Files

| File | Lines | Purpose |
|------|-------|---------|
| `demo_scenarios.py` | ~600 | 8 demo scenarios showcasing features |
| `test_mock_data.py` | ~120 | Test mock data generation |
| `generate_mock_attachments.py` | ~280 | Generate sample PDF, DOCX, XLSX files |

---

## 🔄 Data Flow

### Indexing Flow
```
Email (JSON)
    ↓
app/api/emails.py (POST /emails/index)
    ↓
app/services/email_processor.py (process_email)
    ↓
app/services/document_parser.py (parse attachments)
    ↓
LlamaIndex Documents with metadata
    ↓
app/services/vector_store.py (add_documents)
    ↓
SentenceSplitter (chunking)
    ↓
Embedding Model (vectors)
    ↓
Milvus (storage)
```

### Query Flow
```
Query (JSON)
    ↓
app/api/query.py (POST /query/)
    ↓
app/services/query_engine.py (query)
    ↓
Build metadata filters
    ↓
Milvus retrieval (vector search + filters)
    ↓
Retrieved chunks
    ↓
Ollama LLM (answer generation)
    ↓
Response with citations
```

---

## 🧩 Component Dependencies

```
┌─────────────────────────────────────────────────────────────┐
│                        FastAPI App                          │
│                      (app/main.py)                          │
└──────────────┬──────────────────────────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
┌──────▼─────┐   ┌──────▼─────┐
│  Email API │   │  Query API │
│ (api/      │   │ (api/      │
│  emails.py)│   │  query.py) │
└──────┬─────┘   └──────┬─────┘
       │                │
       │         ┌──────▼──────────┐
       │         │ Query Engine    │
       │         │ (services/      │
       │         │  query_engine)  │
       │         └──────┬──────────┘
       │                │
       │         ┌──────▼──────────┐
       │         │ Vector Store    │
       │         │ (services/      │
    ┌──▼─────────┤  vector_store)  │
    │            └──────┬──────────┘
    │                   │
┌───▼────────┐   ┌──────▼──────────┐
│Email       │   │  Milvus DB      │
│Processor   │   │  (Docker)       │
│(services/) │   └─────────────────┘
└───┬────────┘
    │
┌───▼────────┐   ┌─────────────────┐
│Document    │   │ Ollama LLM      │
│Parser      │   │ (External)      │
│(services/) │   └─────────────────┘
└────────────┘
```

---

## 📦 External Dependencies

### Python Packages (requirements.txt)

| Package | Purpose |
|---------|---------|
| `fastapi` | Web framework |
| `uvicorn` | ASGI server |
| `llama-index` | RAG orchestration |
| `llama-index-vector-stores-milvus` | Milvus integration |
| `llama-index-embeddings-huggingface` | Embedding models |
| `llama-index-llms-ollama` | Ollama integration |
| `pymilvus` | Milvus client |
| `sentence-transformers` | Embedding models |
| `torch` | ML framework |
| `PyPDF2` | PDF parsing |
| `python-docx` | DOCX parsing |
| `openpyxl` | XLSX parsing |
| `beautifulsoup4` | HTML parsing |
| `faker` | Mock data generation |

### External Services

| Service | Purpose | Runs On |
|---------|---------|---------|
| Milvus | Vector database | Docker (port 19530) |
| etcd | Milvus metadata | Docker (port 2379) |
| MinIO | Milvus storage | Docker (port 9000) |
| Ollama | Local LLM | Host machine (port 11434) |

---

## 🎯 Key Design Patterns

### 1. Service Layer Pattern
- Business logic in `app/services/`
- API layer only handles HTTP
- Clear separation of concerns

### 2. Dependency Injection
- Services initialized on startup
- Injected into API routers
- Singleton pattern for global services

### 3. Factory Pattern
- Configuration via `get_settings()`
- Embedding model via `get_embedding_model()`
- Cached instances with `@lru_cache()`

### 4. Repository Pattern
- `VectorStoreService` abstracts Milvus operations
- Could swap Milvus for another vector DB
- Interface-based design

### 5. Strategy Pattern
- Multiple query strategies (summarize, extract, general)
- Different document parsers per file type
- Configurable chunking strategies

---

## 📊 Code Statistics

```
Total Python Files: 18
Total Lines of Code: ~2,500
Total Documentation: ~1,500 lines
Total Test Code: ~1,000 lines

Breakdown:
- Services: ~850 lines
- Models: ~580 lines
- API: ~270 lines
- Utils: ~130 lines
- Tests: ~1,000 lines
- Config: ~40 lines
```

---

## 🔐 Security Considerations

### Current (POC)
- ❌ No authentication
- ❌ No authorization
- ❌ No input sanitization
- ❌ No rate limiting
- ✅ Local LLM (data privacy)
- ✅ Local embeddings (data privacy)

### For Production
- ✅ Add OAuth 2.0 / JWT authentication
- ✅ Implement RBAC authorization
- ✅ Add input validation & sanitization
- ✅ Implement rate limiting
- ✅ Add HTTPS/TLS
- ✅ Implement PII redaction

---

## 🚀 Deployment Notes

### Development
```bash
python -m app.main  # Runs with auto-reload
```

### Production (Suggested)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Future)
Could containerize entire application:
- API in Docker container
- Embedding model in container
- All services orchestrated via docker-compose

---

**This structure demonstrates production-ready code organization and best practices.**
