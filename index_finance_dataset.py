#!/usr/bin/env python3
"""
Index Finance Dataset
Indexes 100 finance emails with PDF/Excel/Word attachments and measures performance
"""

import sys
sys.path.insert(0, '.')

import json
import time
from pathlib import Path
from datetime import datetime
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from app.services.email_processor import EmailProcessor
from app.utils.embeddings import get_embedding_model
from app.models.schemas import OutlookEmail, Attachment

print("\n" + "╔" + "═" * 78 + "╗")
print("║" + " " * 78 + "║")
print("║" + "INDEX FINANCE DATASET - PERFORMANCE TEST".center(78) + "║")
print("║" + "100 Emails with PDF/Excel/Word Attachments".center(78) + "║")
print("║" + " " * 78 + "║")
print("╚" + "═" * 78 + "╝\n")

# =============================================================================
# Step 1: Load Dataset
# =============================================================================
print("="*80)
print("STEP 1: Load Finance Dataset")
print("="*80 + "\n")

dataset_dir = Path("finance_dataset")

if not dataset_dir.exists():
    print("❌ Dataset not found!")
    print("   Please run: ./venv/bin/python3 generate_finance_dataset.py")
    sys.exit(1)

print("📂 Loading emails from finance_dataset/...")

with open(dataset_dir / "emails.json", "r") as f:
    emails_json = json.load(f)

print(f"✅ Loaded {len(emails_json)} emails")

# Load metadata
with open(dataset_dir / "dataset_metadata.json", "r") as f:
    metadata = json.load(f)

print(f"   Date range: {metadata['date_range']['start'][:10]} to {metadata['date_range']['end'][:10]}")
print(f"   Total attachments: {metadata['attachments']['total']}")
print(f"     • PDF: {metadata['attachments']['pdf']}")
print(f"     • Excel: {metadata['attachments']['xlsx']}")
print(f"     • Word: {metadata['attachments']['docx']}")
print()

# =============================================================================
# Step 2: Initialize Components
# =============================================================================
print("="*80)
print("STEP 2: Initialize Indexing Components")
print("="*80 + "\n")

print("🔧 Loading embedding model...")
start_time = time.time()
embed_model = get_embedding_model()
embed_load_time = time.time() - start_time
print(f"✅ Embedding model loaded in {embed_load_time:.2f}s\n")

print("🔌 Connecting to Milvus...")
connections.connect(host="localhost", port="19530")
print("✅ Connected to Milvus\n")

# Create fresh collection
collection_name = "finance_emails_100"
print(f"🗄️  Creating collection: {collection_name}")

if utility.has_collection(collection_name):
    print(f"   Dropping existing collection...")
    utility.drop_collection(collection_name)

fields = [
    FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, auto_id=False, max_length=100),
    FieldSchema(name="email_id", dtype=DataType.VARCHAR, max_length=100),
    FieldSchema(name="subject", dtype=DataType.VARCHAR, max_length=500),
    FieldSchema(name="sender", dtype=DataType.VARCHAR, max_length=200),
    FieldSchema(name="date", dtype=DataType.VARCHAR, max_length=50),
    FieldSchema(name="category", dtype=DataType.VARCHAR, max_length=100),
    FieldSchema(name="doc_type", dtype=DataType.VARCHAR, max_length=50),
    FieldSchema(name="doc_version", dtype=DataType.INT64),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=384)
]

schema = CollectionSchema(fields, description="Finance investment emails dataset")
collection = Collection(collection_name, schema)

index_params = {
    "index_type": "IVF_FLAT",
    "metric_type": "L2",
    "params": {"nlist": 128}
}
collection.create_index(field_name="embedding", index_params=index_params)
collection.load()

print(f"✅ Collection created and indexed\n")

# =============================================================================
# Step 3: Index Emails with Attachments
# =============================================================================
print("="*80)
print("STEP 3: Index 100 Emails with Attachments")
print("="*80 + "\n")

att_dir = dataset_dir / "attachments"

total_start = time.time()
emails_indexed = 0
attachments_indexed = 0
total_chars_indexed = 0
indexing_times = []

print("Progress:")
for i, email_json in enumerate(emails_json, 1):
    email_start = time.time()

    # Parse email
    email = OutlookEmail(**email_json)

    # Load attachment files
    attachment_contents = []
    for att in email.attachments:
        att_path = att_dir / att.name
        if att_path.exists():
            with open(att_path, "rb") as f:
                content_bytes = f.read()
            attachment_contents.append((att, content_bytes))

    # Process email
    email_doc, attachment_docs = EmailProcessor.process_email(email, attachment_contents)

    # Generate embeddings and insert
    all_docs = [email_doc] + attachment_docs

    for doc in all_docs:
        embedding = embed_model.get_text_embedding(doc.text)

        data = {
            "id": doc.id_,
            "email_id": doc.metadata.get("email_id"),
            "subject": doc.metadata.get("subject", ""),
            "sender": doc.metadata.get("sender", ""),
            "date": doc.metadata.get("date", ""),
            "category": doc.metadata.get("categories", [""])[0] if doc.metadata.get("categories") else "",
            "doc_type": str(doc.metadata.get("doc_type", "")).split(".")[-1],
            "doc_version": doc.metadata.get("doc_version", 1),
            "embedding": embedding
        }

        collection.insert([data])
        total_chars_indexed += len(doc.text)

    collection.flush()

    emails_indexed += 1
    attachments_indexed += len(attachment_docs)

    email_time = time.time() - email_start
    indexing_times.append(email_time)

    if i % 10 == 0 or i == 1:
        avg_time = sum(indexing_times) / len(indexing_times)
        print(f"   [{i:3d}/100] Indexed {emails_indexed} emails, {attachments_indexed} attachments | "
              f"Avg: {avg_time:.2f}s/email")

total_time = time.time() - total_start

print()
print(f"✅ Indexing complete!")
print(f"   Total time: {total_time:.2f}s")
print(f"   Average time per email: {total_time/100:.2f}s")
print(f"   Total documents indexed: {collection.num_entities}")
print()

# =============================================================================
# Step 4: Performance Metrics
# =============================================================================
print("="*80)
print("STEP 4: Performance Metrics")
print("="*80 + "\n")

print("📊 INDEXING PERFORMANCE")
print(f"   {'-'*76}\n")

print(f"   Total emails indexed: {emails_indexed}")
print(f"   Total attachments indexed: {attachments_indexed}")
print(f"   Total documents in Milvus: {collection.num_entities}")
print(f"   Total characters indexed: {total_chars_indexed:,}")
print()

print(f"   Total indexing time: {total_time:.2f}s ({total_time/60:.1f} minutes)")
print(f"   Average time per email: {total_time/emails_indexed:.2f}s")
print(f"   Fastest email: {min(indexing_times):.2f}s")
print(f"   Slowest email: {max(indexing_times):.2f}s")
print(f"   Median time: {sorted(indexing_times)[len(indexing_times)//2]:.2f}s")
print()

print(f"   Throughput: {emails_indexed/(total_time/60):.1f} emails/minute")
print(f"   Throughput: {(emails_indexed + attachments_indexed)/(total_time/60):.1f} documents/minute")
print()

# Query performance test
print("📊 QUERY PERFORMANCE (Sample)")
print(f"   {'-'*76}\n")

test_queries = [
    "What are the latest BUY recommendations?",
    "Show me earnings reports from Q4 2024",
    "What is the outlook for technology stocks?",
]

query_times = []

for query in test_queries:
    query_start = time.time()

    query_embedding = embed_model.get_text_embedding(query)

    results = collection.search(
        data=[query_embedding],
        anns_field="embedding",
        param={"metric_type": "L2", "params": {"nprobe": 10}},
        limit=5,
        output_fields=["subject", "sender", "category"]
    )

    query_time = time.time() - query_start
    query_times.append(query_time)

    print(f"   Query: '{query}'")
    print(f"   Time: {query_time*1000:.1f}ms | Found {len(results[0])} results")
    if results[0]:
        print(f"   Top result: {results[0][0].entity.get('subject')[:60]}...")
    print()

print(f"   Average query time: {sum(query_times)/len(query_times)*1000:.1f}ms")
print()

# =============================================================================
# Step 5: Dataset Analysis
# =============================================================================
print("="*80)
print("STEP 5: Indexed Dataset Analysis")
print("="*80 + "\n")

# Query by category
categories = collection.query(
    expr="email_id != ''",
    output_fields=["category"],
    limit=1000
)

from collections import Counter
category_counts = Counter([c['category'] for c in categories if c['category']])

print("📧 EMAILS BY CATEGORY:")
for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"   • {cat}: {count}")
print()

# Query by doc type
doc_types = collection.query(
    expr="email_id != ''",
    output_fields=["doc_type"],
    limit=1000
)

doc_type_counts = Counter([d['doc_type'] for d in doc_types if d['doc_type']])

print("📄 DOCUMENTS BY TYPE:")
for dtype, count in sorted(doc_type_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"   • {dtype}: {count}")
print()

# Recent emails
recent_emails = collection.query(
    expr="email_id != ''",
    output_fields=["subject", "sender", "date", "category"],
    limit=5
)

print("📬 SAMPLE INDEXED EMAILS:")
for email in recent_emails[:5]:
    print(f"   • {email['subject'][:60]}")
    print(f"     From: {email['sender']} | {email['date'][:10]} | Category: {email['category']}")
    print()

# =============================================================================
# Summary
# =============================================================================
print("\n" + "╔" + "═" * 78 + "╗")
print("║" + " " * 78 + "║")
print("║" + "INDEXING COMPLETE - PERFORMANCE TEST SUCCESS".center(78) + "║")
print("║" + " " * 78 + "║")
print("╚" + "═" * 78 + "╝\n")

print("✅ KEY RESULTS:\n")
print(f"   📊 Dataset Size:")
print(f"      • 100 emails indexed")
print(f"      • {attachments_indexed} attachments (PDF/Excel/Word)")
print(f"      • {collection.num_entities} total documents in vector DB")
print()

print(f"   ⚡ Performance:")
print(f"      • Total indexing time: {total_time:.1f}s ({total_time/60:.1f} min)")
print(f"      • Average per email: {total_time/emails_indexed:.2f}s")
print(f"      • Throughput: {emails_indexed/(total_time/60):.1f} emails/min")
print(f"      • Query time: {sum(query_times)/len(query_times)*1000:.1f}ms average")
print()

print(f"   🎯 Scalability Projection:")
days_per_1000 = (total_time / emails_indexed) * 1000 / 86400
print(f"      • 1,000 emails/day: {(total_time/emails_indexed)*1000/60:.1f} minutes")
print(f"      • 10 users @ 1,000 emails/day: {((total_time/emails_indexed)*10000/60)/60:.1f} hours")
print()

print(f"   💾 Storage:")
print(f"      • Collection: {collection_name}")
print(f"      • Documents: {collection.num_entities}")
print(f"      • Vector dimensions: 384")
print(f"      • Characters indexed: {total_chars_indexed:,}")
print()

print("="*80)
print("✅ Finance dataset successfully indexed and ready for queries!")
print("="*80)
print()

print("Next steps:")
print("  • Query the dataset: ./venv/bin/python3 query_with_llm_direct.py")
print("  • View collection: ./venv/bin/python3 show_collection.py")
print("  • Run live queries: ./venv/bin/python3 demo_live_query.py")
print()

connections.disconnect("default")
