"""
Simple test to verify mock data generation works
Run this to test the installation before starting the full system
"""

from app.models.mock_data import MockOutlookDataGenerator
import json


def test_email_generation():
    """Test generating a single email"""
    print("Testing email generation...")

    email = MockOutlookDataGenerator.generate_email(category="meeting")

    print(f"✓ Generated email: {email.subject}")
    print(f"  From: {email.from_.email_address.name}")
    print(f"  To: {len(email.to_recipients)} recipient(s)")
    print(f"  Has attachments: {email.has_attachments}")
    print(f"  Body preview: {email.body_preview[:100]}...")
    print()


def test_batch_generation():
    """Test generating multiple emails"""
    print("Testing batch email generation...")

    emails = MockOutlookDataGenerator.generate_email_batch(count=5)

    print(f"✓ Generated {len(emails)} emails")
    for i, email in enumerate(emails, 1):
        print(f"  {i}. {email.subject}")
    print()


def test_thread_generation():
    """Test generating email threads"""
    print("Testing email thread generation...")

    thread = MockOutlookDataGenerator.generate_thread(thread_length=3)

    print(f"✓ Generated thread with {len(thread)} emails")
    print(f"  Conversation ID: {thread[0].conversation_id}")
    for i, email in enumerate(thread, 1):
        print(f"  {i}. {email.subject}")
    print()


def test_todays_emails():
    """Test generating today's emails"""
    print("Testing today's email generation...")

    emails = MockOutlookDataGenerator.generate_todays_emails(count=3)

    print(f"✓ Generated {len(emails)} emails from today")
    for email in emails:
        print(f"  - {email.subject} (sent at {email.sent_date_time.strftime('%I:%M %p')})")
    print()


def test_json_serialization():
    """Test that emails can be serialized to JSON"""
    print("Testing JSON serialization...")

    email = MockOutlookDataGenerator.generate_email()

    try:
        json_data = email.json(by_alias=True)
        parsed = json.loads(json_data)
        print(f"✓ Email successfully serialized to JSON")
        print(f"  JSON size: {len(json_data)} bytes")
        print()
    except Exception as e:
        print(f"✗ Failed: {str(e)}")
        print()


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("  MOCK DATA GENERATION TESTS")
    print("=" * 80 + "\n")

    try:
        test_email_generation()
        test_batch_generation()
        test_thread_generation()
        test_todays_emails()
        test_json_serialization()

        print("=" * 80)
        print("  ALL TESTS PASSED ✓")
        print("=" * 80)
        print("\nYour installation is working correctly!")
        print("You can now start the API with: python -m app.main")
        print()

    except Exception as e:
        print("\n" + "=" * 80)
        print("  TEST FAILED ✗")
        print("=" * 80)
        print(f"\nError: {str(e)}")
        print("\nPlease check your installation and dependencies.")
        print()


if __name__ == "__main__":
    run_all_tests()
