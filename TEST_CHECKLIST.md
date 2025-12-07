# Testing Checklist

Follow these steps to test the implementation:

## ✅ Phase 1: Environment Setup

### Step 1: Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**Expected Result:** All packages install successfully (may take 5-10 minutes)

---

### Step 2: Start Milvus

```bash
# Start Milvus stack
docker-compose up -d

# Check services are running
docker-compose ps
```

**Expected Result:**
```
NAME                COMMAND                  SERVICE             STATUS
milvus-etcd         "etcd -advertise-cli…"   etcd                running (healthy)
milvus-minio        "/usr/bin/docker-ent…"   minio               running (healthy)
milvus-standalone   "/tini -- milvus run…"   milvus              running (healthy)
```

Wait about 30-60 seconds for all services to be healthy.

---

### Step 3: Check Ollama

```bash
# Check if Ollama is installed
ollama --version

# Check if llama3.1 model is available
ollama list

# If model is missing, pull it
ollama pull llama3.1
```

**Expected Result:** Ollama is installed and llama3.1 model is available

---

## ✅ Phase 2: Test Components

### Step 4: Test Mock Data Generation

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Run mock data test
python3 -m pytest tests/test_mock_data.py -v

# OR run directly
cd /Users/ritwikyadav/work/llama-index-test
PYTHONPATH=. python3 tests/test_mock_data.py
```

**Expected Result:** All tests pass, emails generated successfully

---

### Step 5: Generate Mock Attachments

```bash
# Generate sample PDF, DOCX, XLSX files
cd tests
python3 generate_mock_attachments.py
cd ..

# Verify files were created
ls -lh tests/mock_attachments/
```

**Expected Result:** 9 files created (3 PDFs, 3 DOCX, 3 XLSX)

---

## ✅ Phase 3: Test API

### Step 6: Start the API

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Start the FastAPI server
python3 -m app.main
```

**Expected Result:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
2024-XX-XX XX:XX:XX - app.main - INFO - Starting Email Knowledge Base API
2024-XX-XX XX:XX:XX - app.utils.embeddings - INFO - Initializing embedding model...
2024-XX-XX XX:XX:XX - app.services.vector_store - INFO - Connecting to Milvus...
2024-XX-XX XX:XX:XX - app.main - INFO - All services initialized successfully
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Leave this running in one terminal.

---

### Step 7: Test Health Check

**Open a new terminal**, then:

```bash
# Test health endpoint
curl http://localhost:8000/health
```

**Expected Result:**
```json
{
  "status": "healthy",
  "milvus_connected": true,
  "collection_exists": false,
  "total_documents": 0
}
```

---

### Step 8: Test API Documentation

Open your browser and visit:
- http://localhost:8000/docs (Swagger UI)
- http://localhost:8000/redoc (ReDoc)

**Expected Result:** Interactive API documentation loads successfully

---

## ✅ Phase 4: Test Full Workflow

### Step 9: Run Demo Scenarios

**In a new terminal** (keep API running in the first one):

```bash
# Activate virtual environment
source venv/bin/activate

# Run demo scenarios
python3 tests/demo_scenarios.py
```

**Expected Result:** All 8 demos run successfully:
1. ✓ Health check
2. ✓ Index today's emails
3. ✓ Query and summarize
4. ✓ Extract action items
5. ✓ Filtered queries
6. ✓ Update email
7. ✓ Delete email
8. ✓ Batch indexing

---

### Step 10: Manual API Test

**Test indexing an email:**

```bash
# Create a test email payload
cat > test_email.json << 'EOF'
{
  "email": {
    "id": "test-email-123",
    "conversation_id": "thread-456",
    "subject": "Test Email for POC",
    "body": {
      "content_type": "Text",
      "content": "This is a test email to verify the system is working correctly."
    },
    "body_preview": "This is a test email...",
    "importance": "normal",
    "has_attachments": false,
    "is_read": false,
    "received_date_time": "2024-12-06T10:00:00Z",
    "sent_date_time": "2024-12-06T09:59:00Z",
    "from": {
      "email_address": {
        "address": "test@example.com",
        "name": "Test User"
      }
    },
    "to_recipients": [
      {
        "email_address": {
          "address": "you@example.com",
          "name": "You"
        }
      }
    ],
    "cc_recipients": [],
    "categories": [],
    "attachments": []
  }
}
EOF

# Index the email
curl -X POST "http://localhost:8000/emails/index" \
  -H "Content-Type: application/json" \
  -d @test_email.json
```

**Expected Result:**
```json
{
  "email_id": "test-email-123",
  "status": "success",
  "message": "Email and 0 attachments indexed successfully",
  "indexed_at": "2024-12-06T...",
  "chunks_created": 1,
  "attachments_processed": 0
}
```

---

**Test querying:**

```bash
curl -X POST "http://localhost:8000/query/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the test email about?",
    "top_k": 3,
    "include_citations": true
  }'
```

**Expected Result:** JSON response with answer and citations

---

## ✅ Phase 5: Verification

### Step 11: Check Collection Stats

```bash
curl http://localhost:8000/health
```

**Expected Result:** `total_documents` should be > 0

---

### Step 12: Test Deletion

```bash
# Delete the test email
curl -X DELETE "http://localhost:8000/emails/test-email-123"
```

**Expected Result:**
```json
{
  "email_id": "test-email-123",
  "status": "success",
  "message": "Deleted X document chunks for email",
  "num_deleted": X
}
```

---

## 🐛 Troubleshooting

### Issue: Dependencies fail to install

**Solution:**
```bash
# Update pip
pip install --upgrade pip

# Try installing one by one
pip install fastapi uvicorn pydantic
pip install llama-index
pip install pymilvus
```

---

### Issue: Milvus won't start

**Solution:**
```bash
# Stop and remove containers
docker-compose down

# Remove volumes
docker-compose down -v

# Start fresh
docker-compose up -d

# Check logs
docker-compose logs milvus
```

---

### Issue: Ollama not found

**Solution:**
1. Install Ollama from https://ollama.ai/download
2. Pull the model: `ollama pull llama3.1`
3. Verify: `ollama list`

---

### Issue: Import errors when running tests

**Solution:**
```bash
# Make sure you're in project root
cd /Users/ritwikyadav/work/llama-index-test

# Set PYTHONPATH
export PYTHONPATH=.

# Run with module syntax
python3 -m tests.test_mock_data
```

---

### Issue: API fails to start - Milvus connection error

**Solution:**
```bash
# Check Milvus is running
docker-compose ps

# Check Milvus logs
docker-compose logs milvus | tail -50

# Restart Milvus
docker-compose restart milvus

# Wait 30 seconds, then try API again
```

---

### Issue: Queries timeout or fail

**Solution:**
```bash
# Check Ollama is running
ollama list

# Test Ollama directly
ollama run llama3.1 "Hello"

# If not working, restart Ollama
# (Ollama usually auto-starts, but check system processes)
```

---

## ✅ Success Criteria

You'll know everything is working when:

1. ✅ Mock data tests pass
2. ✅ Milvus is running (docker-compose ps shows healthy)
3. ✅ API starts without errors
4. ✅ Health check returns `"status": "healthy"`
5. ✅ Can index an email successfully
6. ✅ Can query and get responses with citations
7. ✅ Demo scenarios run successfully
8. ✅ Swagger docs are accessible at /docs

---

## 📊 Quick Verification Commands

```bash
# 1. Check virtual environment
which python3  # Should show venv path

# 2. Check Milvus
docker-compose ps  # All should be "running (healthy)"

# 3. Check Ollama
ollama list  # Should show llama3.1

# 4. Check API
curl http://localhost:8000/health  # Should return healthy status

# 5. Check collection
curl http://localhost:8000/health | grep total_documents
```

---

## 🎯 Next Steps After Successful Testing

1. Explore the API docs at http://localhost:8000/docs
2. Try creating custom queries
3. Test with your own email scenarios
4. Experiment with different filters
5. Review the code in `app/` to understand the implementation

---

**Good luck with testing! 🚀**
