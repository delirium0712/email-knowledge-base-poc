#!/usr/bin/env python3
"""
Demo: Create emails, index them, then show the collection
"""

import sys
sys.path.insert(0, '.')

from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from app.models.mock_data import MockOutlookDataGenerator
from app.services.email_processor import EmailProcessor
from app.utils.embeddings import get_embedding_model

print("\n" + "╔" + "═" * 78 + "╗")
print("║" + " " * 78 + "║")
print("║" + "INDEX GENERATION DEMO + COLLECTION VIEW".center(78) + "║")
print("║" + " " * 78 + "║")
print("╚" + "═" * 78 + "╝\n")

# Connect
print("🔌 Connecting to Milvus...")
connections.connect(host="localhost", port="19530")
print("✅ Connected\n")

# Load embedding model
print("🔧 Loading embedding model...")
embed_model = get_embedding_model()
print("✅ Model loaded\n")

# Create collection
collection_name = "email_demo_live"
print("="*80)
print("STEP 1: Create Fresh Collection")
print("="*80 + "\n")

if utility.has_collection(collection_name):
    utility.drop_collection(collection_name)

fields = [
    FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, auto_id=False, max_length=100),
    FieldSchema(name="email_id", dtype=DataType.VARCHAR, max_length=100),
    FieldSchema(name="subject", dtype=DataType.VARCHAR, max_length=500),
    FieldSchema(name="sender", dtype=DataType.VARCHAR, max_length=200),
    FieldSchema(name="date", dtype=DataType.VARCHAR, max_length=50),
    FieldSchema(name="doc_version", dtype=DataType.INT64),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=384)
]

schema = CollectionSchema(fields, description="Live email demo")
collection = Collection(collection_name, schema)

index_params = {
    "index_type": "IVF_FLAT",
    "metric_type": "L2",
    "params": {"nlist": 128}
}
collection.create_index(field_name="embedding", index_params=index_params)
collection.load()

print(f"✅ Collection '{collection_name}' created")
print(f"   Schema: 7 fields")
print(f"   Vector dimension: 384")
print(f"   Initial entities: {collection.num_entities}\n")

# Generate and index 3 emails
print("="*80)
print("STEP 2: Generate and Index 3 Emails")
print("="*80 + "\n")

emails_data = []

for i in range(3):
    email = MockOutlookDataGenerator.generate_email()
    print(f"📧 Email {i+1}: {email.subject}")

    email_doc, _ = EmailProcessor.process_email(email, [])
    embedding = embed_model.get_text_embedding(email_doc.text)

    data = {
        "id": email.id,
        "email_id": email.id,
        "subject": email.subject,
        "sender": email.from_.email_address.address,
        "date": email.received_date_time.isoformat(),
        "doc_version": 1,
        "embedding": embedding
    }
    emails_data.append(data)

print(f"\n💾 Inserting {len(emails_data)} emails into Milvus...")
collection.insert(emails_data)
collection.flush()

print(f"✅ All emails indexed!")
print(f"   Total entities in collection: {collection.num_entities}\n")

# Now show the collection
print("="*80)
print("STEP 3: VIEW CURRENT COLLECTION STATE")
print("="*80 + "\n")

print(f"📊 COLLECTION: {collection_name}")
print(f"   {'=' * 76}\n")

print(f"   Total Entities: {collection.num_entities}")
print(f"   Description: {collection.description}\n")

print(f"   Schema Fields:")
for field in collection.schema.fields:
    field_info = f"      • {field.name}: {field.dtype.name}"
    if field.is_primary:
        field_info += " (PRIMARY)"
    if hasattr(field, 'dim') and field.dim:
        field_info += f" (dim={field.dim})"
    print(field_info)
print()

print(f"   Vector Index:")
indexes = collection.indexes
for idx in indexes:
    print(f"      • Field: {idx.field_name}")
    print(f"        Type: {idx.params.get('index_type')}")
    print(f"        Metric: {idx.params.get('metric_type')}")
print()

# Query and display all emails
results = collection.query(
    expr="email_id != ''",
    output_fields=["email_id", "subject", "sender", "date", "doc_version"],
    limit=100
)

print(f"   📧 INDEXED EMAILS ({len(results)} records):")
print(f"   {'-' * 76}\n")

for i, result in enumerate(results, 1):
    print(f"   {i}. Subject: {result['subject']}")
    print(f"      Email ID: {result['email_id']}")
    print(f"      From: {result['sender']}")
    print(f"      Date: {result['date'][:19]}")
    print(f"      Version: {result['doc_version']}")
    print(f"      Status: ✅ INDEXED WITH 384-DIM VECTOR")
    print()

print(f"   {'-' * 76}")

# Summary
print("\n" + "="*80)
print("SUMMARY")
print("="*80 + "\n")

print(f"✅ Collection Created: {collection_name}")
print(f"✅ Emails Indexed: {len(results)}")
print(f"✅ Vector Embeddings: 384 dimensions each")
print(f"✅ Index Type: IVF_FLAT with L2 metric")
print(f"✅ Total Entities: {collection.num_entities}")
print()

print("🎯 KEY POINTS:")
print("   • Each email has a 384-dimensional vector embedding")
print("   • Emails are searchable by semantic similarity")
print("   • All metadata is stored and queryable")
print("   • Index is ready for CRUD operations")
print()

print("="*80)
print("✅ COLLECTION IS LIVE AND READY FOR QUERIES!")
print("="*80 + "\n")

connections.disconnect("default")
