# Email Knowledge Base POC

A proof-of-concept demonstrating proper vector database management for email indexing and querying using FastAPI, LlamaIndex, Milvus, and local LLM (Ollama).

## 🎯 Problem Statement

Traditional approaches reload/persist the entire vector index on every CRUD operation, which is inefficient and doesn't scale. This POC demonstrates the **correct approach**: incremental operations that modify only the affected documents.

## ✨ Key Features

- **Incremental Indexing**: Add emails without reloading the entire index
- **Incremental Updates**: Update emails by deleting old version and adding new (no full reload)
- **Incremental Deletion**: Remove emails without affecting other documents
- **Metadata Filtering**: Query by date range, sender, document type, etc.
- **RAG Queries**: Natural language queries with citations
- **Microsoft Outlook Integration**: Mock data mimicking real Outlook API responses
- **Multi-format Support**: PDF, DOCX, XLSX, and image (OCR) attachments

## 🏗️ Architecture

```
┌─────────────────┐
│  FastAPI REST   │
│      API        │
└────────┬────────┘
         │
    ┌────┴─────┬──────────────┬─────────────┐
    │          │              │             │
┌───▼───┐  ┌──▼──────┐  ┌───▼────┐  ┌─────▼─────┐
│Email  │  │Document │  │Vector  │  │Query      │
│Proc.  │  │Parser   │  │Store   │  │Engine     │
└───────┘  └─────────┘  └───┬────┘  └─────┬─────┘
                            │              │
                        ┌───▼──────────────▼───┐
                        │   Milvus Vector DB   │
                        └──────────────────────┘
                        ┌──────────────────────┐
                        │  Ollama (Local LLM)  │
                        └──────────────────────┘
```

## 📋 Prerequisites

- Python 3.9+
- Docker & Docker Compose
- Ollama (for local LLM)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt

# Install additional dependencies for mock data generation
pip install reportlab beautifulsoup4
```

### 2. Start Milvus

```bash
docker-compose up -d
```

Wait for all services to be healthy (~1-2 minutes).

### 3. Install and Start Ollama

```bash
# Install Ollama (if not already installed)
# Visit: https://ollama.ai/download

# Pull the model
ollama pull llama3.1

# Ollama runs automatically after installation
```

### 4. Generate Mock Attachments (Optional)

```bash
cd tests
python generate_mock_attachments.py
cd ..
```

### 5. Start the API

```bash
python -m app.main
```

API will be available at: http://localhost:8000

Swagger docs: http://localhost:8000/docs

### 6. Run Demo Scenarios

```bash
python tests/demo_scenarios.py
```

## 📡 API Endpoints

### Email CRUD

- `POST /emails/index` - Index a new email (incremental)
- `PUT /emails/{email_id}` - Update an email (delete old + add new)
- `DELETE /emails/{email_id}` - Delete an email (incremental)
- `POST /emails/batch-index` - Batch index multiple emails

### Query

- `POST /query/` - Natural language query with optional filters
- `POST /query/summarize-today` - Summarize today's emails
- `POST /query/action-items` - Extract action items

### Health

- `GET /health` - Health check and collection statistics

## 🎬 Demo Use Cases

### 1. Index Today's Emails

```bash
curl -X POST "http://localhost:8000/emails/index" \
  -H "Content-Type: application/json" \
  -d '{...email data...}'
```

### 2. Summarize Emails

```bash
curl -X POST "http://localhost:8000/query/summarize-today"
```

### 3. Extract Action Items

```bash
curl -X POST "http://localhost:8000/query/action-items" \
  -d 'start_date=2024-12-01T00:00:00&end_date=2024-12-06T23:59:59'
```

### 4. Query with Filters

```bash
curl -X POST "http://localhost:8000/query/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What did Sarah say about the budget?",
    "filters": {
      "sender": "sarah.johnson@contoso.com",
      "start_date": "2024-12-01T00:00:00"
    },
    "top_k": 5
  }'
```

## 🔑 Key Differentiators

### ❌ Wrong Approach (What NOT to do)

```python
# BAD: Reload entire index on every change
def add_email(email):
    all_documents = load_all_documents_from_db()  # ❌ Expensive
    all_documents.append(new_email_doc)
    index = VectorStoreIndex.from_documents(all_documents)  # ❌ Full rebuild
    persist_index(index)  # ❌ Save everything
```

### ✅ Correct Approach (This POC)

```python
# GOOD: Incremental operations
def add_email(email):
    nodes = create_nodes_from_email(email)
    index.insert_nodes(nodes)  # ✓ Only adds new nodes

def update_email(email_id, new_email):
    delete_by_email_id(email_id)  # ✓ Delete only old version
    add_email(new_email)  # ✓ Add only new version

def delete_email(email_id):
    collection.delete(expr=f'email_id == "{email_id}"')  # ✓ Delete specific nodes
```

## 📊 Logging and Metrics

The system tracks:

- **Workflow Steps**: Email received → parsed → chunked → embedded → stored
- **Indexing Metrics**: Number of documents, chunks created, duration
- **Query Metrics**: Retrieval time, number of results, LLM generation time

Check logs in the console output.

## 🧪 Testing with Mock Data

The POC includes a robust mock data generator (`MockOutlookDataGenerator`) that creates:

- Realistic Microsoft Outlook email responses
- Various email categories (meetings, actions, updates, general)
- Corporate email addresses and domains
- Email threads with conversation IDs
- Sample PDF, DOCX, XLSX attachments

## 📈 Scalability Considerations

- **Volume**: Designed for 1000 emails/day per user, 10 concurrent users
- **Chunk Size**: 512 tokens with 50-token overlap (configurable)
- **Embeddings**: Local model (BGE-small-en-v1.5) for privacy
- **LLM**: Local Ollama (llama3.1) for data security
- **Vector DB**: Milvus for production-grade vector search

## 🔧 Configuration

Edit `.env` to customize:

```env
# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530
MILVUS_COLLECTION_NAME=email_knowledge_base

# Embedding Model
EMBEDDING_MODEL_NAME=BAAI/bge-small-en-v1.5
EMBEDDING_DIM=384

# LLM
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1

# Chunking
CHUNK_SIZE=512
CHUNK_OVERLAP=50
```

## 🐛 Troubleshooting

### Milvus Connection Failed

```bash
# Check if Milvus is running
docker-compose ps

# Restart Milvus
docker-compose restart
```

### Ollama Not Responding

```bash
# Check if Ollama is running
ollama list

# Pull model if missing
ollama pull llama3.1
```

### Embedding Model Download Issues

The embedding model will be downloaded on first run (~90MB). Ensure you have:
- Stable internet connection
- Sufficient disk space (~500MB for model cache)

## 🎯 Use Case Coverage

This POC demonstrates:

1. ✅ Incremental CRUD operations (no full reload)
2. ✅ Email summarization by date/sender
3. ✅ Action item extraction
4. ✅ Semantic search across emails and attachments
5. ✅ Metadata filtering (date, sender, type)
6. ✅ Citation tracking for answers
7. ✅ Batch operations for efficiency
8. ✅ Document versioning
9. ✅ Multi-format attachment parsing
10. ✅ Structured logging and metrics

## 📝 Next Steps for Production

- [ ] Integrate with real Microsoft Graph API
- [ ] Add authentication and authorization
- [ ] Implement user isolation (multi-tenant)
- [ ] Add PII redaction
- [ ] Set up monitoring and alerting
- [ ] Implement backup and disaster recovery
- [ ] Add rate limiting
- [ ] Optimize chunking strategy based on real data
- [ ] Add caching layer for common queries
- [ ] Implement asynchronous processing queue

## 📄 License

MIT License - feel free to use for your projects!

## 🤝 Contributing

This is a POC/demo project. For production use, consider the "Next Steps" above.

---

**Built with**: FastAPI, LlamaIndex, Milvus, Ollama, and ❤️
