"""
Mock Microsoft Outlook API data generator
Simulates realistic email responses from Microsoft Graph API
"""

from faker import Faker
from datetime import datetime, timedelta
import random
import uuid
from typing import List
from .schemas import (
    OutlookEmail,
    OutlookRecipient,
    OutlookEmailAddress,
    OutlookItemBody,
    Attachment,
)

fake = Faker()


class MockOutlookDataGenerator:
    """Generates realistic Microsoft Outlook email data"""

    # Common corporate email domains
    DOMAINS = ["contoso.com", "fabrikam.com", "adventureworks.com", "northwind.com"]

    # Email categories used in Outlook
    CATEGORIES = ["Important", "Meeting", "Action Required", "FYI", "Urgent", "Project"]

    # Sample email subjects by category
    SUBJECTS = {
        "meeting": [
            "Q4 Planning Meeting - Tuesday 2PM",
            "Sync: Project Status Review",
            "Team Standup - Weekly Check-in",
            "Board Meeting Preparation",
            "Client Presentation - Next Steps",
        ],
        "action": [
            "ACTION REQUIRED: Approve Budget Request",
            "Please Review: Contract Terms",
            "Approval Needed: Marketing Campaign",
            "Sign-off Required: Technical Specification",
            "Urgent: Server Maintenance Window",
        ],
        "update": [
            "Project Update: Dashboard Implementation",
            "Weekly Report: Sales Performance",
            "Status Update: Q4 Deliverables",
            "Progress Report: Infrastructure Migration",
            "Update: New Product Launch Timeline",
        ],
        "general": [
            "Re: Question about Azure deployment",
            "FYI: New Security Guidelines",
            "Company All-Hands Meeting Notes",
            "Reminder: Benefits Enrollment Deadline",
            "Welcome to the Team!",
        ],
    }

    # Sample email body templates
    BODY_TEMPLATES = {
        "meeting": """
        <html><body>
        <p>Hi Team,</p>
        <p>This is a reminder for our upcoming meeting scheduled for {meeting_time}.</p>
        <p><strong>Agenda:</strong></p>
        <ul>
            <li>Review Q4 objectives</li>
            <li>Discuss resource allocation</li>
            <li>Budget planning for next quarter</li>
            <li>Action items from last meeting</li>
        </ul>
        <p>Please come prepared with your updates. See attached agenda for details.</p>
        <p>Best regards,<br>{sender_name}</p>
        </body></html>
        """,
        "action": """
        <html><body>
        <p>Hi {recipient_name},</p>
        <p>I need your approval on the following items by <strong>{deadline}</strong>:</p>
        <ol>
            <li>Budget allocation: $50,000 for Q4 marketing campaign</li>
            <li>New vendor contract - see attached PDF</li>
            <li>Updated project timeline</li>
        </ol>
        <p>Please review the attached documents and let me know if you have any questions.</p>
        <p>Thanks,<br>{sender_name}</p>
        </body></html>
        """,
        "update": """
        <html><body>
        <p>Hello Team,</p>
        <p>Here's the weekly status update for the {project_name} project:</p>
        <p><strong>Completed:</strong></p>
        <ul>
            <li>Database migration to Azure SQL</li>
            <li>API endpoint implementation (80% complete)</li>
            <li>Initial security audit</li>
        </ul>
        <p><strong>In Progress:</strong></p>
        <ul>
            <li>Frontend dashboard development</li>
            <li>Integration testing</li>
        </ul>
        <p><strong>Blockers:</strong> None at this time.</p>
        <p>See attached Excel spreadsheet for detailed metrics.</p>
        <p>Regards,<br>{sender_name}</p>
        </body></html>
        """,
        "general": """
        <html><body>
        <p>Hi {recipient_name},</p>
        <p>{content}</p>
        <p>Let me know if you need any additional information.</p>
        <p>Best,<br>{sender_name}</p>
        </body></html>
        """,
    }

    @staticmethod
    def generate_email_address(name: str = None, domain: str = None) -> OutlookEmailAddress:
        """Generate a realistic corporate email address"""
        if not name:
            name = fake.name()
        if not domain:
            domain = random.choice(MockOutlookDataGenerator.DOMAINS)

        # Create email from name
        first, last = name.split()[0], name.split()[-1]
        # Remove special characters to avoid double dots
        first = first.replace(".", "").replace("'", "")
        last = last.replace(".", "").replace("'", "")
        email = f"{first.lower()}.{last.lower()}@{domain}"

        return OutlookEmailAddress(address=email, name=name)

    @staticmethod
    def generate_recipients(count: int = 1) -> List[OutlookRecipient]:
        """Generate list of email recipients"""
        return [
            OutlookRecipient(
                email_address=MockOutlookDataGenerator.generate_email_address()
            )
            for _ in range(count)
        ]

    @staticmethod
    def generate_attachment(
        filename: str = None, content_type: str = "application/pdf", size_kb: int = None
    ) -> Attachment:
        """Generate mock attachment metadata"""
        if not filename:
            extensions = {
                "application/pdf": "pdf",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
                "image/png": "png",
            }
            ext = extensions.get(content_type, "pdf")
            filename = f"{fake.word()}_{random.randint(1, 999)}.{ext}"

        if not size_kb:
            size_kb = random.randint(50, 5000)  # 50KB to 5MB

        return Attachment(
            id=str(uuid.uuid4()),
            name=filename,
            content_type=content_type,
            size=size_kb * 1024,
            is_inline=False,
            last_modified_datetime=datetime.now() - timedelta(hours=random.randint(1, 48)),
        )

    @staticmethod
    def generate_email(
        category: str = None,
        with_attachments: bool = None,
        days_ago: int = None,
    ) -> OutlookEmail:
        """Generate a complete mock Outlook email"""

        # Random category if not specified
        if not category:
            category = random.choice(list(MockOutlookDataGenerator.SUBJECTS.keys()))

        # Random attachment decision
        if with_attachments is None:
            with_attachments = random.choice([True, False])

        # Date handling
        if days_ago is None:
            days_ago = random.randint(0, 30)

        received_time = datetime.now() - timedelta(days=days_ago, hours=random.randint(0, 23))
        sent_time = received_time - timedelta(minutes=random.randint(1, 10))

        # Generate sender and recipients
        sender_name = fake.name()
        sender = OutlookRecipient(
            email_address=MockOutlookDataGenerator.generate_email_address(sender_name)
        )
        to_recipients = MockOutlookDataGenerator.generate_recipients(random.randint(1, 3))
        cc_recipients = (
            MockOutlookDataGenerator.generate_recipients(random.randint(1, 2))
            if random.random() > 0.5
            else []
        )

        # Subject
        subject = random.choice(MockOutlookDataGenerator.SUBJECTS[category])

        # Body
        template = MockOutlookDataGenerator.BODY_TEMPLATES.get(
            category, MockOutlookDataGenerator.BODY_TEMPLATES["general"]
        )
        body_content = template.format(
            sender_name=sender_name,
            recipient_name=to_recipients[0].email_address.name,
            meeting_time=(received_time + timedelta(days=2)).strftime("%A at %I:%M %p"),
            deadline=(received_time + timedelta(days=7)).strftime("%B %d, %Y"),
            project_name=random.choice(["Azure Migration", "CRM System", "Mobile App", "Analytics Platform"]),
            content="Just wanted to follow up on our conversation from yesterday. I've attached the documents we discussed.",
        )

        body = OutlookItemBody(content_type="HTML", content=body_content)
        body_preview = body_content[:100].replace("<html>", "").replace("<body>", "").replace("<p>", "")

        # Attachments
        attachments = []
        if with_attachments:
            num_attachments = random.randint(1, 3)
            attachment_types = [
                "application/pdf",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ]
            for _ in range(num_attachments):
                attachments.append(
                    MockOutlookDataGenerator.generate_attachment(
                        content_type=random.choice(attachment_types)
                    )
                )

        # Categories
        email_categories = [random.choice(MockOutlookDataGenerator.CATEGORIES)] if random.random() > 0.5 else []

        return OutlookEmail(
            id=str(uuid.uuid4()),
            conversation_id=str(uuid.uuid4()),
            subject=subject,
            body=body,
            body_preview=body_preview,
            importance=random.choice(["normal", "normal", "normal", "high", "low"]),  # Most are normal
            has_attachments=with_attachments,
            is_read=random.choice([True, False]),
            received_date_time=received_time,
            sent_date_time=sent_time,
            **{"from": sender},
            to_recipients=to_recipients,
            cc_recipients=cc_recipients,
            categories=email_categories,
            attachments=attachments if attachments else [],
        )

    @staticmethod
    def generate_email_batch(count: int = 10) -> List[OutlookEmail]:
        """Generate a batch of emails with varied content"""
        emails = []
        for _ in range(count):
            emails.append(MockOutlookDataGenerator.generate_email())
        return emails

    @staticmethod
    def generate_todays_emails(count: int = 5) -> List[OutlookEmail]:
        """Generate emails from today"""
        return [
            MockOutlookDataGenerator.generate_email(days_ago=0) for _ in range(count)
        ]

    @staticmethod
    def generate_thread(thread_length: int = 4) -> List[OutlookEmail]:
        """Generate an email thread (same conversation_id)"""
        conversation_id = str(uuid.uuid4())
        thread = []

        for i in range(thread_length):
            email = MockOutlookDataGenerator.generate_email(days_ago=thread_length - i)
            email.conversation_id = conversation_id
            email.subject = f"Re: " * i + "Project Discussion"
            thread.append(email)

        return thread
