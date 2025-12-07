#!/usr/bin/env python3
"""
Show Current Milvus Collection
Displays all data currently stored in the vector database
"""

import sys
sys.path.insert(0, '.')

from pymilvus import connections, utility, Collection, DataType
import json

print("\n" + "╔" + "═" * 78 + "╗")
print("║" + " " * 78 + "║")
print("║" + "MILVUS COLLECTION VIEWER".center(78) + "║")
print("║" + "Displaying Current Vector Database State".center(78) + "║")
print("║" + " " * 78 + "║")
print("╚" + "═" * 78 + "╝\n")

# Connect to Milvus
print("🔌 Connecting to Milvus...")
try:
    connections.connect(host="localhost", port="19530")
    print("✅ Connected to Milvus at localhost:19530\n")
except Exception as e:
    print(f"❌ Failed to connect: {str(e)}\n")
    sys.exit(1)

# List all collections
print("="*80)
print("ALL COLLECTIONS IN MILVUS")
print("="*80 + "\n")

collections = utility.list_collections()
print(f"📊 Total Collections: {len(collections)}\n")

if collections:
    for i, coll_name in enumerate(collections, 1):
        print(f"   {i}. {coll_name}")
    print()
else:
    print("   (No collections found)\n")

# Show details for each collection
for coll_name in collections:
    print("\n" + "="*80)
    print(f"COLLECTION: {coll_name}")
    print("="*80 + "\n")

    try:
        collection = Collection(coll_name)
        collection.load()

        # Basic stats
        print(f"📊 Collection Statistics:")
        print(f"   Name: {coll_name}")
        print(f"   Total Entities: {collection.num_entities}")
        print(f"   Description: {collection.description or 'N/A'}")
        print()

        # Schema information
        print(f"📋 Schema:")
        for field in collection.schema.fields:
            field_info = f"   • {field.name}: {field.dtype.name}"
            if field.is_primary:
                field_info += " (PRIMARY KEY)"
            if hasattr(field, 'dim') and field.dim:
                field_info += f" (dim={field.dim})"
            print(field_info)
        print()

        # Index information
        print(f"🔍 Indexes:")
        indexes = collection.indexes
        if indexes:
            for idx in indexes:
                print(f"   • Field: {idx.field_name}")
                print(f"     Type: {idx.params.get('index_type', 'N/A')}")
                print(f"     Metric: {idx.params.get('metric_type', 'N/A')}")
        else:
            print("   (No indexes)")
        print()

        # Query all data
        print(f"📧 DATA IN COLLECTION:")
        print(f"   {'=' * 76}")

        if collection.num_entities == 0:
            print(f"   (Collection is empty)")
        else:
            # Get all field names except vector
            output_fields = [f.name for f in collection.schema.fields
                           if f.dtype != DataType.FLOAT_VECTOR and f.dtype != DataType.BINARY_VECTOR]

            try:
                # Query all data
                results = collection.query(
                    expr="id != ''",
                    output_fields=output_fields,
                    limit=1000
                )

                print(f"   Total Records: {len(results)}\n")

                # Group by email_id if field exists
                if 'email_id' in output_fields:
                    # Group by unique email_ids
                    email_groups = {}
                    for result in results:
                        email_id = result.get('email_id', 'unknown')
                        if email_id not in email_groups:
                            email_groups[email_id] = []
                        email_groups[email_id].append(result)

                    print(f"   Unique Emails: {len(email_groups)}\n")

                    for i, (email_id, records) in enumerate(email_groups.items(), 1):
                        first_record = records[0]

                        print(f"   📧 Email {i}:")
                        print(f"      Email ID: {email_id}")

                        if 'subject' in first_record:
                            print(f"      Subject: {first_record['subject']}")

                        if 'sender' in first_record:
                            print(f"      Sender: {first_record['sender']}")

                        if 'date' in first_record:
                            print(f"      Date: {first_record['date'][:19]}")

                        if 'doc_version' in first_record:
                            versions = set(r.get('doc_version', 1) for r in records)
                            print(f"      Version: {', '.join(map(str, versions))}")

                        print(f"      Records: {len(records)} (chunks/versions)")
                        print()

                else:
                    # Just display all records
                    for i, result in enumerate(results, 1):
                        print(f"   Record {i}:")
                        for key, value in result.items():
                            if isinstance(value, str) and len(value) > 100:
                                value = value[:100] + "..."
                            print(f"      {key}: {value}")
                        print()

            except Exception as e:
                print(f"   ❌ Error querying data: {str(e)}")

        print(f"   {'=' * 76}")

    except Exception as e:
        print(f"❌ Error accessing collection '{coll_name}': {str(e)}\n")

print("\n" + "="*80)
print("END OF COLLECTION REPORT")
print("="*80 + "\n")

# Disconnect
connections.disconnect("default")
print("✅ Disconnected from Milvus\n")
