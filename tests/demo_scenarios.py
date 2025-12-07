"""
Demo scenarios for testing the Email Knowledge Base POC
"""

import requests
import json
from datetime import datetime, timedelta
from app.models.mock_data import MockOutlookDataGenerator

# API base URL
BASE_URL = "http://localhost:8000"


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def demo_1_index_todays_emails():
    """Demo 1: Index today's emails (demonstrating incremental indexing)"""
    print_section("DEMO 1: Index Today's Emails (Incremental Indexing)")

    # Generate 5 emails from today
    emails = MockOutlookDataGenerator.generate_todays_emails(count=5)

    print(f"Generated {len(emails)} mock emails for today\n")

    for i, email in enumerate(emails, 1):
        print(f"Indexing email {i}/{len(emails)}: {email.subject}")

        payload = {
            "email": email.dict(by_alias=True)
        }

        response = requests.post(f"{BASE_URL}/emails/index", json=payload)

        if response.status_code == 201:
            result = response.json()
            print(f"  ✓ Status: {result['status']}")
            print(f"  ✓ Chunks created: {result['chunks_created']}")
            print(f"  ✓ Message: {result['message']}\n")
        else:
            print(f"  ✗ Failed: {response.text}\n")

    print("KEY POINT: Each email was indexed incrementally without reloading the entire index!")


def demo_2_query_todays_emails():
    """Demo 2: Query and summarize today's emails"""
    print_section("DEMO 2: Summarize Today's Emails")

    print("Querying: Summarize all emails from today\n")

    response = requests.post(f"{BASE_URL}/query/summarize-today")

    if response.status_code == 200:
        result = response.json()
        print("ANSWER:")
        print("-" * 80)
        print(result['answer'])
        print("-" * 80)

        print("\nCITATIONS:")
        for i, citation in enumerate(result['citations'], 1):
            print(f"\n{i}. Email: {citation['subject']}")
            print(f"   From: {citation['sender']}")
            print(f"   Date: {citation['date']}")
            print(f"   Snippet: {citation['snippet'][:100]}...")

        print(f"\nMetrics: {result['metadata']}")
    else:
        print(f"Failed: {response.text}")


def demo_3_update_email():
    """Demo 3: Update an email (demonstrating incremental update)"""
    print_section("DEMO 3: Update an Email (Incremental Update)")

    # Generate an email
    email = MockOutlookDataGenerator.generate_email(category="action")

    print(f"Step 1: Index original email")
    print(f"Subject: {email.subject}\n")

    # Index it
    payload = {"email": email.dict(by_alias=True)}
    response = requests.post(f"{BASE_URL}/emails/index", json=payload)

    if response.status_code == 201:
        print(f"  ✓ Original email indexed\n")
    else:
        print(f"  ✗ Failed to index: {response.text}\n")
        return

    # Update the email
    print(f"Step 2: Update email with new content")
    email.body.content = email.body.content + "\n\nUPDATE: This item has been completed."
    email.subject = email.subject + " [UPDATED]"

    update_payload = {
        "email": email.dict(by_alias=True),
        "version": 2
    }

    response = requests.put(f"{BASE_URL}/emails/{email.id}", json=update_payload)

    if response.status_code == 200:
        result = response.json()
        print(f"  ✓ Email updated to version 2")
        print(f"  ✓ Message: {result['message']}\n")
    else:
        print(f"  ✗ Failed to update: {response.text}\n")

    print("KEY POINT: Email was updated by deleting old version and adding new version.")
    print("No full index reload was required!")


def demo_4_delete_email():
    """Demo 4: Delete an email (demonstrating incremental deletion)"""
    print_section("DEMO 4: Delete an Email (Incremental Deletion)")

    # Generate and index an email
    email = MockOutlookDataGenerator.generate_email()

    print(f"Step 1: Index email to be deleted")
    print(f"Subject: {email.subject}\n")

    payload = {"email": email.dict(by_alias=True)}
    response = requests.post(f"{BASE_URL}/emails/index", json=payload)

    if response.status_code == 201:
        print(f"  ✓ Email indexed\n")
    else:
        print(f"  ✗ Failed to index: {response.text}\n")
        return

    # Delete it
    print(f"Step 2: Delete email from index")

    response = requests.delete(f"{BASE_URL}/emails/{email.id}")

    if response.status_code == 200:
        result = response.json()
        print(f"  ✓ Email deleted")
        print(f"  ✓ Message: {result['message']}")
        print(f"  ✓ Chunks deleted: {result['num_deleted']}\n")
    else:
        print(f"  ✗ Failed to delete: {response.text}\n")

    print("KEY POINT: Email was deleted incrementally without reloading the entire index!")


def demo_5_filtered_queries():
    """Demo 5: Advanced queries with metadata filtering"""
    print_section("DEMO 5: Advanced Queries with Metadata Filtering")

    # First, index some emails from different dates and senders
    print("Setting up test data...")

    sender1_name = "Sarah Johnson"
    sender1_email = "sarah.johnson@contoso.com"

    sender2_name = "Mike Chen"
    sender2_email = "mike.chen@contoso.com"

    # Create emails with specific senders
    for i in range(3):
        email = MockOutlookDataGenerator.generate_email(category="action", days_ago=0)
        email.from_.email_address.name = sender1_name
        email.from_.email_address.address = sender1_email

        payload = {"email": email.dict(by_alias=True)}
        requests.post(f"{BASE_URL}/emails/index", json=payload)

    for i in range(2):
        email = MockOutlookDataGenerator.generate_email(category="meeting", days_ago=0)
        email.from_.email_address.name = sender2_name
        email.from_.email_address.address = sender2_email

        payload = {"email": email.dict(by_alias=True)}
        requests.post(f"{BASE_URL}/emails/index", json=payload)

    print("✓ Test data indexed\n")

    # Query 1: Filter by sender
    print(f"Query 1: What did {sender1_name} say?")

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    query_payload = {
        "query": f"Summarize the key points from emails from {sender1_name}",
        "filters": {
            "sender": sender1_email,
            "start_date": today.isoformat(),
        },
        "top_k": 5,
        "include_citations": True
    }

    response = requests.post(f"{BASE_URL}/query/", json=query_payload)

    if response.status_code == 200:
        result = response.json()
        print("\nANSWER:")
        print("-" * 80)
        print(result['answer'])
        print("-" * 80)
        print(f"\nFound {len(result['citations'])} relevant emails\n")
    else:
        print(f"Failed: {response.text}\n")


def demo_6_extract_action_items():
    """Demo 6: Extract action items from emails"""
    print_section("DEMO 6: Extract Action Items")

    # Index some action-oriented emails
    print("Indexing action-oriented emails...\n")

    for i in range(3):
        email = MockOutlookDataGenerator.generate_email(category="action", days_ago=0)
        payload = {"email": email.dict(by_alias=True)}
        requests.post(f"{BASE_URL}/emails/index", json=payload)

    print("✓ Action emails indexed\n")

    print("Extracting action items from today's emails...")

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    response = requests.post(
        f"{BASE_URL}/query/action-items",
        params={
            "start_date": today.isoformat(),
            "end_date": datetime.now().isoformat()
        }
    )

    if response.status_code == 200:
        result = response.json()
        print("\nACTION ITEMS:")
        print("-" * 80)
        print(result['answer'])
        print("-" * 80)

        print("\nSOURCES:")
        for citation in result['citations']:
            print(f"  - {citation['subject']} (from {citation['sender']})")
    else:
        print(f"Failed: {response.text}")


def demo_7_batch_indexing():
    """Demo 7: Batch indexing multiple emails"""
    print_section("DEMO 7: Batch Indexing (Efficient Bulk Operations)")

    # Generate a batch of emails
    emails = MockOutlookDataGenerator.generate_email_batch(count=10)

    print(f"Batch indexing {len(emails)} emails at once...\n")

    payload = [{"email": email.dict(by_alias=True)} for email in emails]

    response = requests.post(f"{BASE_URL}/emails/batch-index", json=payload)

    if response.status_code == 200:
        results = response.json()

        successful = sum(1 for r in results if r['status'] == 'success')
        failed = sum(1 for r in results if r['status'] == 'failed')

        print(f"✓ Batch indexing completed:")
        print(f"  - Successful: {successful}")
        print(f"  - Failed: {failed}")
        print(f"  - Total chunks created: {sum(r['chunks_created'] for r in results)}\n")

        print("KEY POINT: All emails were indexed incrementally in batch.")
        print("No full reload was required!")
    else:
        print(f"Failed: {response.text}")


def demo_8_health_check():
    """Demo 8: Health check and collection stats"""
    print_section("DEMO 8: System Health and Statistics")

    response = requests.get(f"{BASE_URL}/health")

    if response.status_code == 200:
        result = response.json()

        print("SYSTEM STATUS:")
        print(f"  Status: {result['status']}")
        print(f"  Milvus Connected: {result['milvus_connected']}")
        print(f"  Collection Exists: {result['collection_exists']}")
        print(f"  Total Documents: {result['total_documents']}")
    else:
        print(f"Failed: {response.text}")


def run_all_demos():
    """Run all demo scenarios"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "  EMAIL KNOWLEDGE BASE POC - DEMONSTRATION".center(78) + "║")
    print("║" + "  Showcasing Incremental Vector DB Operations".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝")

    try:
        demo_8_health_check()
        demo_1_index_todays_emails()
        demo_2_query_todays_emails()
        demo_6_extract_action_items()
        demo_5_filtered_queries()
        demo_3_update_email()
        demo_4_delete_email()
        demo_7_batch_indexing()

        print_section("DEMONSTRATION COMPLETE")
        print("KEY TAKEAWAYS:")
        print("  1. All CRUD operations were INCREMENTAL - no full index reload")
        print("  2. Metadata filtering enables precise queries")
        print("  3. Citations provide source tracking for answers")
        print("  4. Batch operations are efficient and scalable")
        print("  5. System demonstrates proper vector DB management\n")

    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API at", BASE_URL)
        print("Make sure the API is running with: python -m app.main")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


if __name__ == "__main__":
    run_all_demos()
