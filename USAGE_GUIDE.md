# Usage Guide - Email Knowledge Base POC

## Table of Contents
1. [Setup](#setup)
2. [Starting the System](#starting-the-system)
3. [API Usage Examples](#api-usage-examples)
4. [Demo Scenarios](#demo-scenarios)
5. [Understanding the Architecture](#understanding-the-architecture)
6. [Common Issues](#common-issues)

---

## Setup

### Automated Setup (Recommended)

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Start Milvus with Docker
- Generate mock attachments
- Check for Ollama installation

### Manual Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start Milvus
docker-compose up -d

# 4. Generate mock data
cd tests && python generate_mock_attachments.py && cd ..

# 5. Install Ollama (if not installed)
# Visit: https://ollama.ai/download

# 6. Pull LLM model
ollama pull llama3.1
```

---

## Starting the System

### 1. Ensure Services are Running

```bash
# Check Milvus
docker-compose ps

# Check Ollama
ollama list
```

### 2. Start the API

```bash
# Activate virtual environment if not already activated
source venv/bin/activate

# Start the API
python -m app.main
```

The API will be available at:
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## API Usage Examples

### Example 1: Index a New Email

```python
import requests
from app.models.mock_data import MockOutlookDataGenerator

# Generate a mock email
email = MockOutlookDataGenerator.generate_email(category="action")

# Index it
response = requests.post(
    "http://localhost:8000/emails/index",
    json={"email": email.dict(by_alias=True)}
)

print(response.json())
```

**cURL Example:**

```bash
curl -X POST "http://localhost:8000/emails/index" \
  -H "Content-Type: application/json" \
  -d '{
    "email": {
      "id": "unique-email-id-123",
      "conversation_id": "thread-id-456",
      "subject": "Q4 Budget Approval Required",
      "body": {
        "content_type": "HTML",
        "content": "<p>Please approve the Q4 budget...</p>"
      },
      "from": {
        "email_address": {
          "address": "john.doe@contoso.com",
          "name": "John Doe"
        }
      },
      "to_recipients": [...],
      "received_date_time": "2024-12-06T10:30:00Z",
      ...
    }
  }'
```

### Example 2: Query Emails

```python
import requests

# Simple query
response = requests.post(
    "http://localhost:8000/query/",
    json={
        "query": "Summarize emails about budget",
        "top_k": 5,
        "include_citations": True
    }
)

result = response.json()
print("Answer:", result['answer'])
print("Citations:", result['citations'])
```

### Example 3: Query with Filters

```python
import requests
from datetime import datetime, timedelta

# Query emails from specific sender in last week
start_date = datetime.now() - timedelta(days=7)

response = requests.post(
    "http://localhost:8000/query/",
    json={
        "query": "What did Sarah say about the project?",
        "filters": {
            "sender": "sarah.johnson@contoso.com",
            "start_date": start_date.isoformat(),
            "end_date": datetime.now().isoformat()
        },
        "top_k": 10,
        "include_citations": True
    }
)

print(response.json())
```

### Example 4: Update an Email

```python
import requests

email_id = "email-123"

# Update email with new version
response = requests.put(
    f"http://localhost:8000/emails/{email_id}",
    json={
        "email": updated_email_data,
        "version": 2
    }
)

print(response.json())
```

### Example 5: Delete an Email

```python
import requests

email_id = "email-123"

response = requests.delete(f"http://localhost:8000/emails/{email_id}")
print(response.json())
```

### Example 6: Batch Index Emails

```python
import requests
from app.models.mock_data import MockOutlookDataGenerator

# Generate multiple emails
emails = MockOutlookDataGenerator.generate_email_batch(count=20)

# Batch index
payload = [{"email": email.dict(by_alias=True)} for email in emails]

response = requests.post(
    "http://localhost:8000/emails/batch-index",
    json=payload
)

results = response.json()
print(f"Indexed {len(results)} emails")
```

---

## Demo Scenarios

### Running All Demos

```bash
python tests/demo_scenarios.py
```

This will demonstrate:
1. Health check and system status
2. Incremental email indexing
3. Query and summarization
4. Action item extraction
5. Filtered queries
6. Email updates
7. Email deletion
8. Batch indexing

### Running Individual Demos

```python
from tests.demo_scenarios import *

# Run specific demo
demo_1_index_todays_emails()
demo_2_query_todays_emails()
demo_5_filtered_queries()
```

---

## Understanding the Architecture

### Data Flow: Indexing an Email

```
1. Email arrives via API
   ↓
2. EmailProcessor extracts body and metadata
   ↓
3. DocumentParser parses attachments (PDF, DOCX, etc.)
   ↓
4. LlamaIndex creates Document objects with metadata
   ↓
5. SentenceSplitter chunks documents (512 tokens)
   ↓
6. Embedding model converts chunks to vectors
   ↓
7. VectorStoreService.add_documents() inserts into Milvus
   ✓ INCREMENTAL - No full reload!
```

### Data Flow: Querying

```
1. Query arrives via API
   ↓
2. QueryEngineService builds metadata filters
   ↓
3. VectorIndexRetriever finds similar chunks
   ↓
4. Filtered by metadata (date, sender, etc.)
   ↓
5. Retrieved chunks sent to LLM (Ollama)
   ↓
6. LLM generates answer with context
   ↓
7. Citations extracted from source nodes
   ↓
8. Response returned to user
```

### Key Components

1. **EmailProcessor**: Converts Outlook emails to LlamaIndex Documents
2. **DocumentParser**: Extracts text from PDF, DOCX, XLSX, images
3. **VectorStoreService**: Manages Milvus operations (CRUD)
4. **QueryEngineService**: Handles RAG queries with filtering
5. **Milvus**: Vector database for semantic search
6. **Ollama**: Local LLM for answer generation

---

## Common Issues

### Issue: Milvus Connection Failed

**Symptoms:**
- API fails to start
- Error: "Failed to connect to Milvus"

**Solution:**
```bash
# Check if Milvus is running
docker-compose ps

# If not running, start it
docker-compose up -d

# Wait for services to be ready
sleep 30

# Restart API
python -m app.main
```

### Issue: Ollama Not Responding

**Symptoms:**
- Queries timeout
- Error: "Failed to generate response"

**Solution:**
```bash
# Check Ollama status
ollama list

# If model missing, pull it
ollama pull llama3.1

# Test Ollama directly
ollama run llama3.1 "Hello"
```

### Issue: Embedding Model Download Fails

**Symptoms:**
- Long startup time
- Connection timeout during model download

**Solution:**
```bash
# Pre-download the model manually
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-en-v1.5')"
```

### Issue: Import Errors

**Symptoms:**
- ModuleNotFoundError

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Run from project root
python -m app.main
```

### Issue: Demo Script Fails

**Symptoms:**
- Connection refused
- 404 errors

**Solution:**
```bash
# Ensure API is running first
python -m app.main

# In another terminal, run demo
python tests/demo_scenarios.py
```

---

## Advanced Usage

### Custom Chunking Strategy

Edit `.env`:
```env
CHUNK_SIZE=1024
CHUNK_OVERLAP=100
```

### Different Embedding Model

Edit `.env`:
```env
EMBEDDING_MODEL_NAME=sentence-transformers/all-mpnet-base-v2
EMBEDDING_DIM=768
```

Note: Must restart API and recreate collection.

### Different LLM

Edit `.env`:
```env
OLLAMA_MODEL=mistral
```

Then pull the model:
```bash
ollama pull mistral
```

### Monitoring Logs

```bash
# Run with detailed logging
LOG_LEVEL=DEBUG python -m app.main
```

### Viewing Milvus Collections

```python
from pymilvus import connections, utility, Collection

connections.connect(host="localhost", port="19530")

# List collections
print(utility.list_collections())

# Get collection stats
collection = Collection("email_knowledge_base")
collection.load()
print(f"Total entities: {collection.num_entities}")
```

---

## Performance Tips

1. **Batch Indexing**: Use `/emails/batch-index` for bulk operations
2. **Metadata Filters**: Always use filters to reduce search space
3. **Top K**: Adjust `top_k` based on your needs (lower = faster)
4. **Embedding Model**: Smaller models are faster but less accurate
5. **LLM Selection**: Smaller Ollama models respond faster

---

## Next Steps

1. Explore the Swagger docs at http://localhost:8000/docs
2. Run the demo scenarios to see all features
3. Try creating your own email scenarios
4. Experiment with different query types
5. Test metadata filtering combinations

For production deployment, see the "Next Steps for Production" section in README.md.
