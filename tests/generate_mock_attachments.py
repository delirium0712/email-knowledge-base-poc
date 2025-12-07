"""
Generate mock PDF, DOCX, and XLSX attachments for testing
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from docx import Document
from openpyxl import Workbook
from datetime import datetime
import os


def generate_sample_pdf(filepath: str, content_type: str = "general"):
    """Generate a sample PDF document"""
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter

    if content_type == "financial":
        # Financial Report PDF
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1 * inch, height - 1 * inch, "Q4 2024 Financial Report")

        c.setFont("Helvetica", 12)
        y = height - 1.5 * inch

        c.drawString(1 * inch, y, "Executive Summary")
        y -= 0.3 * inch
        c.setFont("Helvetica", 10)

        lines = [
            "This report presents the financial performance for Q4 2024.",
            "",
            "Key Highlights:",
            "• Revenue: $2.5M (15% increase YoY)",
            "• Operating Expenses: $1.8M",
            "• Net Profit: $700K",
            "• EBITDA Margin: 28%",
            "",
            "Revenue Breakdown:",
            "• Product Sales: $1.5M (60%)",
            "• Services: $800K (32%)",
            "• Licensing: $200K (8%)",
            "",
            "Budget Allocation for Q1 2025:",
            "• Marketing: $300K",
            "• R&D: $400K",
            "• Operations: $200K",
            "• Sales: $250K",
        ]

        for line in lines:
            c.drawString(1.2 * inch, y, line)
            y -= 0.2 * inch

    elif content_type == "meeting":
        # Meeting Agenda PDF
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1 * inch, height - 1 * inch, "Q4 Planning Meeting Agenda")

        c.setFont("Helvetica", 10)
        y = height - 1.5 * inch

        c.drawString(1 * inch, y, f"Date: {datetime.now().strftime('%B %d, %Y')}")
        y -= 0.2 * inch
        c.drawString(1 * inch, y, "Location: Conference Room B")
        y -= 0.4 * inch

        c.setFont("Helvetica-Bold", 12)
        c.drawString(1 * inch, y, "Agenda Items:")
        y -= 0.3 * inch

        c.setFont("Helvetica", 10)
        items = [
            "1. Welcome and Introductions (10 min)",
            "2. Q3 Performance Review (20 min)",
            "   - Revenue targets vs actuals",
            "   - Key achievements",
            "   - Challenges faced",
            "",
            "3. Q4 Objectives Discussion (30 min)",
            "   - Product roadmap priorities",
            "   - Resource allocation",
            "   - Budget planning",
            "",
            "4. Team Updates (15 min)",
            "   - Engineering: New feature releases",
            "   - Marketing: Campaign performance",
            "   - Sales: Pipeline review",
            "",
            "5. Action Items and Next Steps (10 min)",
            "6. Q&A (15 min)",
        ]

        for item in items:
            c.drawString(1.2 * inch, y, item)
            y -= 0.2 * inch

    else:
        # General Contract/Proposal
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1 * inch, height - 1 * inch, "Vendor Service Agreement")

        c.setFont("Helvetica", 10)
        y = height - 1.5 * inch

        lines = [
            "This Service Agreement ('Agreement') is entered into as of",
            f"{datetime.now().strftime('%B %d, %Y')} between:",
            "",
            "Provider: Contoso Cloud Services Inc.",
            "Client: Fabrikam Manufacturing Ltd.",
            "",
            "1. Services Provided",
            "   The Provider agrees to deliver cloud infrastructure services",
            "   including hosting, backup, and security management.",
            "",
            "2. Term",
            "   This agreement is valid for 12 months starting from the",
            "   effective date, with automatic renewal unless terminated.",
            "",
            "3. Fees and Payment",
            "   - Monthly fee: $5,000",
            "   - Payment terms: Net 30 days",
            "   - Late payment penalty: 1.5% per month",
            "",
            "4. Service Level Agreement",
            "   - Uptime guarantee: 99.9%",
            "   - Support response time: 4 hours for critical issues",
            "   - Scheduled maintenance windows: Sundays 2-6 AM EST",
        ]

        for line in lines:
            c.drawString(1.2 * inch, y, line)
            y -= 0.2 * inch

    c.save()


def generate_sample_docx(filepath: str, content_type: str = "general"):
    """Generate a sample DOCX document"""
    doc = Document()

    if content_type == "proposal":
        doc.add_heading("Project Proposal: Customer Portal Enhancement", 0)

        doc.add_heading("Executive Summary", level=1)
        doc.add_paragraph(
            "This proposal outlines the enhancement plan for our customer-facing web portal. "
            "The project aims to improve user experience, add self-service capabilities, "
            "and integrate with our new CRM system."
        )

        doc.add_heading("Objectives", level=1)
        objectives = [
            "Redesign user interface with modern, responsive design",
            "Implement self-service account management features",
            "Integrate real-time order tracking",
            "Add chatbot support for common inquiries",
            "Improve page load performance by 50%",
        ]
        for obj in objectives:
            doc.add_paragraph(obj, style="List Bullet")

        doc.add_heading("Timeline", level=1)
        doc.add_paragraph("Phase 1 (Months 1-2): UI/UX Design and Prototyping")
        doc.add_paragraph("Phase 2 (Months 3-4): Frontend Development")
        doc.add_paragraph("Phase 3 (Months 5-6): Backend Integration and Testing")
        doc.add_paragraph("Phase 4 (Month 7): UAT and Deployment")

        doc.add_heading("Budget Estimate", level=1)
        doc.add_paragraph("Design: $30,000")
        doc.add_paragraph("Development: $80,000")
        doc.add_paragraph("Testing & QA: $20,000")
        doc.add_paragraph("Project Management: $15,000")
        doc.add_paragraph("Total: $145,000")

    elif content_type == "technical":
        doc.add_heading("Technical Specification: API Gateway Implementation", 0)

        doc.add_heading("Overview", level=1)
        doc.add_paragraph(
            "This document describes the technical architecture and implementation "
            "details for the new API Gateway service that will handle all external "
            "API requests to our microservices infrastructure."
        )

        doc.add_heading("Architecture", level=1)
        doc.add_paragraph(
            "The API Gateway will be built using Kong Gateway, deployed on Kubernetes "
            "with the following components:"
        )
        components = [
            "Kong Gateway (2 instances for HA)",
            "PostgreSQL database for configuration",
            "Redis for caching and rate limiting",
            "Prometheus for metrics collection",
            "OAuth2 authentication service",
        ]
        for comp in components:
            doc.add_paragraph(comp, style="List Bullet")

        doc.add_heading("Key Features", level=1)
        features = [
            "Request/Response transformation",
            "Rate limiting (1000 req/min per API key)",
            "JWT token validation",
            "Request logging and analytics",
            "Circuit breaker pattern for resilience",
        ]
        for feat in features:
            doc.add_paragraph(feat, style="List Bullet")

    else:
        doc.add_heading("Meeting Notes: Team Sync - Azure Migration", 0)

        doc.add_paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        doc.add_paragraph("Attendees: Sarah Johnson, Mike Chen, Emily Davis, Robert Wilson")

        doc.add_heading("Discussion Points", level=1)

        doc.add_heading("Database Migration", level=2)
        doc.add_paragraph(
            "The team reviewed the plan for migrating our SQL Server databases to Azure SQL. "
            "Mike confirmed that the schema conversion is 95% complete. Remaining work includes "
            "stored procedure optimization for Azure."
        )

        doc.add_heading("Application Refactoring", level=2)
        doc.add_paragraph(
            "Emily provided an update on refactoring the monolithic application into microservices. "
            "Three services have been successfully deployed to AKS (Azure Kubernetes Service). "
            "The authentication service is next on the roadmap."
        )

        doc.add_heading("Action Items", level=1)
        actions = [
            "Mike: Complete stored procedure migration by Friday",
            "Emily: Deploy authentication service to staging environment",
            "Sarah: Schedule security review with InfoSec team",
            "Robert: Update project timeline and communicate to stakeholders",
        ]
        for action in actions:
            doc.add_paragraph(action, style="List Bullet")

    doc.save(filepath)


def generate_sample_xlsx(filepath: str, content_type: str = "general"):
    """Generate a sample XLSX spreadsheet"""
    wb = Workbook()

    if content_type == "metrics":
        ws = wb.active
        ws.title = "Project Metrics"

        # Headers
        headers = ["Week", "Stories Completed", "Bugs Fixed", "Code Coverage %", "Deployment Success Rate"]
        ws.append(headers)

        # Sample data
        data = [
            ["Week 1", 8, 12, 78, 95],
            ["Week 2", 10, 8, 81, 98],
            ["Week 3", 7, 15, 83, 92],
            ["Week 4", 12, 6, 85, 100],
            ["Week 5", 9, 10, 87, 97],
            ["Week 6", 11, 7, 89, 98],
        ]

        for row in data:
            ws.append(row)

        # Budget sheet
        ws2 = wb.create_sheet("Budget Tracking")
        ws2.append(["Category", "Budgeted", "Actual", "Variance", "% Used"])
        budget_data = [
            ["Engineering", 200000, 185000, 15000, 92.5],
            ["Marketing", 80000, 82000, -2000, 102.5],
            ["Operations", 50000, 48000, 2000, 96.0],
            ["Sales", 120000, 115000, 5000, 95.8],
        ]
        for row in budget_data:
            ws2.append(row)

    elif content_type == "status":
        ws = wb.active
        ws.title = "Project Status"

        ws.append(["Task ID", "Task Name", "Assignee", "Status", "Due Date", "Priority"])

        tasks = [
            ["T-101", "Database schema design", "Mike Chen", "Completed", "2024-11-15", "High"],
            ["T-102", "API endpoint implementation", "Sarah Johnson", "In Progress", "2024-12-01", "High"],
            ["T-103", "Frontend component library", "Emily Davis", "In Progress", "2024-12-10", "Medium"],
            ["T-104", "Integration testing", "Robert Wilson", "Not Started", "2024-12-15", "Medium"],
            ["T-105", "Documentation", "Sarah Johnson", "Not Started", "2024-12-20", "Low"],
            ["T-106", "Performance optimization", "Mike Chen", "Not Started", "2024-12-18", "High"],
        ]

        for task in tasks:
            ws.append(task)

    else:
        ws = wb.active
        ws.title = "Sales Report"

        ws.append(["Month", "Region", "Product", "Units Sold", "Revenue", "Sales Rep"])

        sales_data = [
            ["November", "North", "Product A", 150, 75000, "John Smith"],
            ["November", "North", "Product B", 200, 100000, "John Smith"],
            ["November", "South", "Product A", 180, 90000, "Jane Doe"],
            ["November", "South", "Product C", 90, 135000, "Jane Doe"],
            ["November", "East", "Product B", 220, 110000, "Bob Wilson"],
            ["November", "West", "Product A", 160, 80000, "Alice Brown"],
        ]

        for row in sales_data:
            ws.append(row)

    wb.save(filepath)


if __name__ == "__main__":
    # Create output directory
    output_dir = "mock_attachments"
    os.makedirs(output_dir, exist_ok=True)

    # Generate PDFs
    generate_sample_pdf(f"{output_dir}/Q4_Financial_Report.pdf", "financial")
    generate_sample_pdf(f"{output_dir}/Meeting_Agenda.pdf", "meeting")
    generate_sample_pdf(f"{output_dir}/Vendor_Contract.pdf", "general")

    # Generate DOCX files
    generate_sample_docx(f"{output_dir}/Project_Proposal.docx", "proposal")
    generate_sample_docx(f"{output_dir}/Technical_Spec.docx", "technical")
    generate_sample_docx(f"{output_dir}/Meeting_Notes.docx", "general")

    # Generate XLSX files
    generate_sample_xlsx(f"{output_dir}/Project_Metrics.xlsx", "metrics")
    generate_sample_xlsx(f"{output_dir}/Status_Report.xlsx", "status")
    generate_sample_xlsx(f"{output_dir}/Sales_Data.xlsx", "general")

    print(f"Generated 9 mock attachments in {output_dir}/")
