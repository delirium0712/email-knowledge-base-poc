# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Python 3.9+
- Docker & Docker Compose
- Ollama (download from https://ollama.ai)

### Installation

```bash
# 1. Run the automated setup script
chmod +x setup.sh
./setup.sh

# 2. Start the API (in one terminal)
source venv/bin/activate
python -m app.main

# 3. Run the demo (in another terminal)
source venv/bin/activate
python tests/demo_scenarios.py
```

That's it! 🎉

---

## 📋 Manual Steps (if needed)

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Milvus
docker-compose up -d

# Wait for Milvus to be ready (30 seconds)
sleep 30

# Pull LLM model
ollama pull llama3.1

# Start API
python -m app.main
```

---

## 🧪 Quick Test

```bash
# Test mock data generation
python tests/test_mock_data.py

# Run full demo
python tests/demo_scenarios.py
```

---

## 📚 API Access

Once running:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 💡 Quick Examples

### Index an Email
```bash
curl -X POST "http://localhost:8000/emails/index" \
  -H "Content-Type: application/json" \
  -d @sample_email.json
```

### Query Emails
```bash
curl -X POST "http://localhost:8000/query/" \
  -H "Content-Type: application/json" \
  -d '{"query": "Summarize emails about budget", "top_k": 5}'
```

### Summarize Today's Emails
```bash
curl -X POST "http://localhost:8000/query/summarize-today"
```

### Health Check
```bash
curl http://localhost:8000/health
```

---

## 🔧 Common Issues

### Milvus not starting?
```bash
docker-compose restart
docker-compose ps  # Check status
```

### Ollama not working?
```bash
ollama list        # Check models
ollama pull llama3.1  # Download model
```

### Import errors?
```bash
source venv/bin/activate  # Activate virtual environment
pip install -r requirements.txt  # Reinstall dependencies
```

---

## 📖 Next Steps

1. Read **USAGE_GUIDE.md** for detailed examples
2. Read **PROJECT_SUMMARY.md** for architecture details
3. Explore the Swagger docs at http://localhost:8000/docs
4. Check out the code in `app/` directory

---

## 🎯 Key Concepts

This POC demonstrates:
- ✅ **Incremental indexing** (no full reload)
- ✅ **Metadata filtering** (date, sender, type)
- ✅ **RAG queries** (answers with citations)
- ✅ **CRUD operations** (add, update, delete)
- ✅ **Batch operations** (efficient bulk indexing)

---

**Questions?** Check the documentation or explore the code!
