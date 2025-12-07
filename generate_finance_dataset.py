#!/usr/bin/env python3
"""
Generate 100 Realistic Finance/Investment Emails for Equity Research
Simulates emails an investor/analyst would receive with PDF reports, Excel models, etc.
"""

import sys
sys.path.insert(0, '.')

import random
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.units import inch
from docx import Document as DocxDocument
from docx.shared import Inches, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
import io
import uuid
from pathlib import Path
from app.models.schemas import (
    OutlookEmail, OutlookItemBody, OutlookRecipient,
    OutlookEmailAddress, Attachment
)

print("\n" + "╔" + "═" * 78 + "╗")
print("║" + " " * 78 + "║")
print("║" + "FINANCE EMAIL DATASET GENERATOR".center(78) + "║")
print("║" + "100 Equity Research & Investment Emails".center(78) + "║")
print("║" + " " * 78 + "║")
print("╚" + "═" * 78 + "╝\n")

# =============================================================================
# Finance Data Templates
# =============================================================================

COMPANIES = [
    {"ticker": "AAPL", "name": "Apple Inc.", "sector": "Technology", "price": 175.43},
    {"ticker": "MSFT", "name": "Microsoft Corp", "sector": "Technology", "price": 378.91},
    {"ticker": "GOOGL", "name": "Alphabet Inc", "sector": "Technology", "price": 141.80},
    {"ticker": "AMZN", "name": "Amazon.com Inc", "sector": "Consumer", "price": 151.94},
    {"ticker": "NVDA", "name": "NVIDIA Corp", "sector": "Technology", "price": 495.22},
    {"ticker": "TSLA", "name": "Tesla Inc", "sector": "Automotive", "price": 238.72},
    {"ticker": "META", "name": "Meta Platforms", "sector": "Technology", "price": 338.79},
    {"ticker": "JPM", "name": "JPMorgan Chase", "sector": "Financials", "price": 156.72},
    {"ticker": "V", "name": "Visa Inc", "sector": "Financials", "price": 259.13},
    {"ticker": "WMT", "name": "Walmart Inc", "sector": "Retail", "price": 163.42},
    {"ticker": "JNJ", "name": "Johnson & Johnson", "sector": "Healthcare", "price": 156.15},
    {"ticker": "PG", "name": "Procter & Gamble", "sector": "Consumer", "price": 155.23},
    {"ticker": "UNH", "name": "UnitedHealth Group", "sector": "Healthcare", "price": 524.31},
    {"ticker": "HD", "name": "Home Depot", "sector": "Retail", "price": 345.67},
    {"ticker": "BAC", "name": "Bank of America", "sector": "Financials", "price": 34.21},
]

ANALYSTS = [
    {"name": "Sarah Chen", "firm": "Goldman Sachs", "email": "sarah.chen@gs.com"},
    {"name": "Michael Rodriguez", "firm": "Morgan Stanley", "email": "m.rodriguez@morganstanley.com"},
    {"name": "Emily Thompson", "firm": "JP Morgan", "email": "emily.thompson@jpmorgan.com"},
    {"name": "David Kim", "firm": "Bank of America", "email": "david.kim@bofa.com"},
    {"name": "Jennifer Martinez", "firm": "Citigroup", "email": "j.martinez@citi.com"},
    {"name": "Robert Johnson", "firm": "Wells Fargo Securities", "email": "r.johnson@wellsfargo.com"},
    {"name": "Lisa Wang", "firm": "Barclays", "email": "lisa.wang@barclays.com"},
    {"name": "James Anderson", "firm": "Deutsche Bank", "email": "james.anderson@db.com"},
    {"name": "Maria Garcia", "firm": "Credit Suisse", "email": "maria.garcia@credit-suisse.com"},
    {"name": "Thomas Lee", "firm": "Jefferies", "email": "thomas.lee@jefferies.com"},
]

INVESTOR_EMAIL = "portfolio.manager@hedgefund.com"
INVESTOR_NAME = "Portfolio Manager"

EMAIL_CATEGORIES = {
    "Research Report": 0.25,
    "Earnings Alert": 0.15,
    "Market Commentary": 0.15,
    "Investment Recommendation": 0.15,
    "Quarterly Results": 0.10,
    "Financial Model": 0.10,
    "Conference Call": 0.10,
}

# =============================================================================
# PDF Generators
# =============================================================================

def generate_research_report_pdf(company, analyst, rating, target_price):
    """Generate equity research report PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=30,
        alignment=1  # Center
    )

    story.append(Paragraph(f"{analyst['firm']} Equity Research", title_style))
    story.append(Spacer(1, 0.2*inch))

    # Company header
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.HexColor('#2c5f8d'),
    )
    story.append(Paragraph(f"{company['name']} ({company['ticker']})", header_style))
    story.append(Paragraph(f"Rating: <b>{rating}</b> | Target Price: <b>${target_price}</b>", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))

    # Key metrics table
    data = [
        ['Metric', 'Value'],
        ['Current Price', f"${company['price']:.2f}"],
        ['Target Price', f"${target_price:.2f}"],
        ['Upside/Downside', f"{((target_price/company['price']-1)*100):.1f}%"],
        ['Market Cap', f"${random.randint(50, 3000)} B"],
        ['P/E Ratio', f"{random.uniform(15, 45):.1f}x"],
        ['EPS (TTM)', f"${random.uniform(2, 25):.2f}"],
        ['Revenue Growth (YoY)', f"{random.uniform(-5, 35):.1f}%"],
    ]

    table = Table(data, colWidths=[3*inch, 2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    story.append(table)
    story.append(Spacer(1, 0.3*inch))

    # Investment thesis
    story.append(Paragraph("<b>Investment Thesis</b>", styles['Heading3']))

    theses = [
        f"Strong revenue growth driven by {random.choice(['product innovation', 'market expansion', 'operational efficiency', 'strategic acquisitions'])}",
        f"Margin expansion expected due to {random.choice(['cost optimization', 'pricing power', 'economies of scale', 'product mix'])}",
        f"Market share gains in {random.choice(['core markets', 'emerging segments', 'international markets', 'new product categories'])}",
        f"Favorable industry dynamics with {random.choice(['increasing demand', 'consolidation trends', 'regulatory tailwinds', 'technological disruption'])}",
    ]

    for thesis in theses:
        story.append(Paragraph(f"• {thesis}", styles['Normal']))

    story.append(Spacer(1, 0.2*inch))

    # Risks
    story.append(Paragraph("<b>Key Risks</b>", styles['Heading3']))
    risks = [
        f"{random.choice(['Regulatory', 'Competitive', 'Macroeconomic', 'Operational'])} challenges",
        f"{random.choice(['Supply chain', 'Demand', 'Currency', 'Interest rate'])} headwinds",
        f"Execution risks related to {random.choice(['integration', 'transformation', 'expansion', 'innovation'])}",
    ]

    for risk in risks:
        story.append(Paragraph(f"• {risk}", styles['Normal']))

    story.append(Spacer(1, 0.3*inch))

    # Footer
    footer = Paragraph(f"<i>Analyst: {analyst['name']} | {analyst['firm']} | {datetime.now().strftime('%B %d, %Y')}</i>",
                      styles['Normal'])
    story.append(footer)

    doc.build(story)
    return buffer.getvalue()

def generate_earnings_report_pdf(company, quarter, year):
    """Generate quarterly earnings report PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()

    # Title
    story.append(Paragraph(f"{company['name']} - Q{quarter} {year} Earnings Report", styles['Title']))
    story.append(Spacer(1, 0.3*inch))

    # Financial highlights
    revenue = random.uniform(10, 100)
    eps = random.uniform(1, 5)
    revenue_growth = random.uniform(-5, 25)

    data = [
        ['Financial Metric', 'Q' + str(quarter) + ' ' + str(year), 'YoY Change'],
        ['Revenue', f"${revenue:.2f}B", f"{revenue_growth:+.1f}%"],
        ['EPS (Diluted)', f"${eps:.2f}", f"{random.uniform(-10, 30):+.1f}%"],
        ['Operating Margin', f"{random.uniform(15, 40):.1f}%", f"{random.uniform(-2, 5):+.1f} pts"],
        ['Free Cash Flow', f"${random.uniform(2, 20):.2f}B", f"{random.uniform(-10, 25):+.1f}%"],
    ]

    table = Table(data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5f8d')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    story.append(table)
    story.append(Spacer(1, 0.3*inch))

    # Commentary
    story.append(Paragraph("<b>Management Commentary</b>", styles['Heading3']))
    story.append(Paragraph(
        f"The company delivered {['strong', 'solid', 'mixed'][random.randint(0,2)]} results for Q{quarter}, "
        f"with revenue {'exceeding' if revenue_growth > 10 else 'meeting'} expectations. "
        f"Management remains {['optimistic', 'cautious', 'confident'][random.randint(0,2)]} about future growth prospects.",
        styles['Normal']
    ))

    doc.build(story)
    return buffer.getvalue()

# =============================================================================
# Excel Financial Model Generator
# =============================================================================

def generate_financial_model_excel(company):
    """Generate Excel financial model"""
    buffer = io.BytesIO()
    wb = Workbook()

    # Income Statement
    ws1 = wb.active
    ws1.title = "Income Statement"

    # Header
    ws1['A1'] = f"{company['name']} - Financial Model"
    ws1['A1'].font = Font(size=14, bold=True, color="FFFFFF")
    ws1['A1'].fill = PatternFill(start_color="1F4788", end_color="1F4788", fill_type="solid")
    ws1.merge_cells('A1:F1')

    # Column headers
    headers = ['($ millions)', '2022A', '2023A', '2024E', '2025E', '2026E']
    for col, header in enumerate(headers, 1):
        cell = ws1.cell(row=3, column=col)
        cell.value = header
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

    # Financial data
    base_revenue = random.uniform(50, 200)
    growth_rate = random.uniform(0.08, 0.25)

    rows = [
        ('Revenue', [base_revenue * (1 + growth_rate)**i for i in range(-2, 3)]),
        ('Cost of Revenue', [base_revenue * (1 + growth_rate)**i * random.uniform(0.35, 0.55) for i in range(-2, 3)]),
        ('Gross Profit', None),  # Formula
        ('Operating Expenses', [base_revenue * (1 + growth_rate)**i * random.uniform(0.20, 0.30) for i in range(-2, 3)]),
        ('EBIT', None),  # Formula
        ('Net Income', None),  # Formula
    ]

    row_num = 4
    for label, values in rows:
        ws1.cell(row=row_num, column=1).value = label
        ws1.cell(row=row_num, column=1).font = Font(bold=True)

        if values:
            for col, value in enumerate(values, 2):
                ws1.cell(row=row_num, column=col).value = round(value, 1)
                ws1.cell(row=row_num, column=col).number_format = '#,##0.0'

        row_num += 1

    # Add formulas
    for col in range(2, 7):
        col_letter = chr(64 + col)
        # Gross Profit = Revenue - COGS
        ws1[f'{col_letter}6'] = f'={col_letter}4-{col_letter}5'
        # EBIT = Gross Profit - OpEx
        ws1[f'{col_letter}8'] = f'={col_letter}6-{col_letter}7'
        # Net Income = EBIT * 0.79 (21% tax)
        ws1[f'{col_letter}9'] = f'={col_letter}8*0.79'

    # Balance Sheet
    ws2 = wb.create_sheet("Balance Sheet")
    ws2['A1'] = "Balance Sheet Summary"
    ws2['A1'].font = Font(size=12, bold=True)

    assets = ['Cash', 'Accounts Receivable', 'Inventory', 'PP&E', 'Intangibles']
    for i, asset in enumerate(assets, 3):
        ws2.cell(row=i, column=1).value = asset
        ws2.cell(row=i, column=2).value = round(random.uniform(5, 50), 1)

    # Cash Flow
    ws3 = wb.create_sheet("Cash Flow")
    ws3['A1'] = "Cash Flow Statement"
    ws3['A1'].font = Font(size=12, bold=True)

    wb.save(buffer)
    return buffer.getvalue()

# =============================================================================
# Word Document Generator
# =============================================================================

def generate_investment_memo_docx(company, analyst, recommendation):
    """Generate investment memorandum Word document"""
    buffer = io.BytesIO()
    doc = DocxDocument()

    # Title
    title = doc.add_heading(f'Investment Memorandum: {company["name"]}', 0)
    title.alignment = 1  # Center

    # Metadata
    doc.add_paragraph(f'Analyst: {analyst["name"]}, {analyst["firm"]}')
    doc.add_paragraph(f'Date: {datetime.now().strftime("%B %d, %Y")}')
    doc.add_paragraph(f'Recommendation: {recommendation}')
    doc.add_paragraph('')

    # Executive Summary
    doc.add_heading('Executive Summary', 1)
    doc.add_paragraph(
        f'We recommend a {recommendation} rating on {company["name"]} ({company["ticker"]}) based on '
        f'strong fundamentals, favorable industry dynamics, and attractive valuation. '
        f'The company is well-positioned to capitalize on {random.choice(["secular growth trends", "market share gains", "operational improvements", "strategic initiatives"])}.'
    )

    # Key Points
    doc.add_heading('Key Investment Points', 1)
    points = [
        f'Revenue growth of {random.uniform(10, 25):.1f}% expected over next 12 months',
        f'Margin expansion driven by {random.choice(["operating leverage", "cost optimization", "pricing power"])}',
        f'Strong competitive position in {company["sector"]} sector',
        f'Attractive valuation at {random.uniform(12, 25):.1f}x forward P/E',
    ]
    for point in points:
        doc.add_paragraph(point, style='List Bullet')

    # Valuation
    doc.add_heading('Valuation Analysis', 1)
    doc.add_paragraph(
        f'Our DCF model suggests a fair value of ${random.uniform(company["price"]*1.1, company["price"]*1.5):.2f} per share, '
        f'implying {random.uniform(10, 50):.0f}% upside from current levels.'
    )

    # Table
    table = doc.add_table(rows=4, cols=2)
    table.style = 'Light Grid Accent 1'

    table.cell(0, 0).text = 'Valuation Metric'
    table.cell(0, 1).text = 'Value'
    table.cell(1, 0).text = 'P/E (NTM)'
    table.cell(1, 1).text = f'{random.uniform(15, 30):.1f}x'
    table.cell(2, 0).text = 'EV/EBITDA'
    table.cell(2, 1).text = f'{random.uniform(10, 20):.1f}x'
    table.cell(3, 0).text = 'Price/Sales'
    table.cell(3, 1).text = f'{random.uniform(2, 8):.1f}x'

    doc.save(buffer)
    return buffer.getvalue()

# =============================================================================
# Email Generator
# =============================================================================

def generate_finance_email(email_num, total_emails):
    """Generate a single finance/investment email with attachments"""

    # Select category
    category = random.choices(
        list(EMAIL_CATEGORIES.keys()),
        weights=list(EMAIL_CATEGORIES.values())
    )[0]

    company = random.choice(COMPANIES)
    analyst = random.choice(ANALYSTS)

    # Generate email based on category
    email_id = str(uuid.uuid4())
    conversation_id = str(uuid.uuid4())

    # Date in the past 90 days
    days_ago = random.randint(0, 90)
    received_date = datetime.now() - timedelta(days=days_ago)
    sent_date = received_date - timedelta(minutes=random.randint(1, 30))

    attachments = []
    attachment_contents = []

    if category == "Research Report":
        rating = random.choice(["BUY", "OUTPERFORM", "HOLD", "UNDERPERFORM", "SELL"])
        target_price = company["price"] * random.uniform(0.8, 1.4)

        subject = f"{company['ticker']}: {rating} - {analyst['firm']} Equity Research"
        body_content = f"""
        <html><body>
        <p>Dear {INVESTOR_NAME},</p>
        <p>Please find attached our latest equity research report on <strong>{company['name']} ({company['ticker']})</strong>.</p>

        <p><strong>Rating:</strong> {rating}<br>
        <strong>Target Price:</strong> ${target_price:.2f}<br>
        <strong>Current Price:</strong> ${company['price']:.2f}<br>
        <strong>Upside/Downside:</strong> {((target_price/company['price']-1)*100):.1f}%</p>

        <p>Our analysis suggests {['strong', 'moderate', 'limited'][random.randint(0,2)]} upside potential driven by:
        <ul>
            <li>Robust revenue growth momentum</li>
            <li>Margin expansion opportunities</li>
            <li>Favorable industry dynamics</li>
        </ul></p>

        <p>Please review the attached report for detailed analysis.</p>

        <p>Best regards,<br>
        {analyst['name']}<br>
        {analyst['firm']} Equity Research</p>
        </body></html>
        """

        # Generate PDF attachment
        pdf_bytes = generate_research_report_pdf(company, analyst, rating, target_price)
        att = Attachment(
            id=str(uuid.uuid4()),
            name=f"{company['ticker']}_Research_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
            content_type="application/pdf",
            size=len(pdf_bytes),
            is_inline=False,
            last_modified_datetime=received_date
        )
        attachments.append(att)
        attachment_contents.append((att, pdf_bytes))

    elif category == "Earnings Alert":
        quarter = random.randint(1, 4)
        year = 2024

        subject = f"EARNINGS ALERT: {company['ticker']} Reports Q{quarter} {year} Results"
        body_content = f"""
        <html><body>
        <p>Dear {INVESTOR_NAME},</p>
        <p><strong>{company['name']}</strong> reported {quarter}Q{year} earnings after market close.</p>

        <p><strong>Key Highlights:</strong></p>
        <ul>
            <li>EPS: ${random.uniform(1, 5):.2f} vs. ${random.uniform(1, 5):.2f} est. ({'Beat' if random.random() > 0.4 else 'Miss'})</li>
            <li>Revenue: ${random.uniform(20, 100):.2f}B vs. ${random.uniform(20, 100):.2f}B est.</li>
            <li>Guidance: {'Raised' if random.random() > 0.5 else 'Maintained'}</li>
        </ul>

        <p>Attached is our detailed earnings analysis.</p>

        <p>Regards,<br>{analyst['name']}</p>
        </body></html>
        """

        # Generate earnings PDF
        pdf_bytes = generate_earnings_report_pdf(company, quarter, year)
        att = Attachment(
            id=str(uuid.uuid4()),
            name=f"{company['ticker']}_Q{quarter}{year}_Earnings.pdf",
            content_type="application/pdf",
            size=len(pdf_bytes),
            is_inline=False,
            last_modified_datetime=received_date
        )
        attachments.append(att)
        attachment_contents.append((att, pdf_bytes))

    elif category == "Financial Model":
        subject = f"{company['ticker']} - Updated Financial Model"
        body_content = f"""
        <html><body>
        <p>Hi {INVESTOR_NAME},</p>
        <p>Please find attached our updated 5-year financial model for <strong>{company['name']}</strong>.</p>

        <p>Key updates include:
        <ul>
            <li>Revised revenue assumptions based on recent guidance</li>
            <li>Updated margin estimates</li>
            <li>Refreshed valuation multiples</li>
        </ul></p>

        <p>Our DCF suggests a fair value of ${random.uniform(company['price']*0.9, company['price']*1.3):.2f} per share.</p>

        <p>Let me know if you have any questions.</p>

        <p>Best,<br>{analyst['name']}</p>
        </body></html>
        """

        # Generate Excel model
        excel_bytes = generate_financial_model_excel(company)
        att = Attachment(
            id=str(uuid.uuid4()),
            name=f"{company['ticker']}_Financial_Model_{datetime.now().strftime('%Y%m%d')}.xlsx",
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            size=len(excel_bytes),
            is_inline=False,
            last_modified_datetime=received_date
        )
        attachments.append(att)
        attachment_contents.append((att, excel_bytes))

    elif category == "Investment Recommendation":
        recommendation = random.choice(["BUY", "HOLD", "SELL"])

        subject = f"Investment Recommendation: {recommendation} - {company['ticker']}"
        body_content = f"""
        <html><body>
        <p>Dear {INVESTOR_NAME},</p>
        <p>We are issuing a <strong>{recommendation}</strong> recommendation on {company['name']} ({company['ticker']}).</p>

        <p>Please review the attached investment memorandum for our detailed thesis.</p>

        <p>Key catalysts include:
        <ul>
            <li>{random.choice(['New product launches', 'Market expansion', 'Cost reduction initiatives', 'Strategic partnerships'])}</li>
            <li>{random.choice(['Improving industry dynamics', 'Regulatory tailwinds', 'Technology adoption', 'Margin expansion'])}</li>
        </ul></p>

        <p>Happy to discuss.</p>

        <p>Regards,<br>{analyst['name']}<br>{analyst['firm']}</p>
        </body></html>
        """

        # Generate investment memo
        docx_bytes = generate_investment_memo_docx(company, analyst, recommendation)
        att = Attachment(
            id=str(uuid.uuid4()),
            name=f"{company['ticker']}_Investment_Memo.docx",
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            size=len(docx_bytes),
            is_inline=False,
            last_modified_datetime=received_date
        )
        attachments.append(att)
        attachment_contents.append((att, docx_bytes))

    else:  # Market Commentary or other
        subject = random.choice([
            f"Market Update: {company['sector']} Sector Outlook",
            f"Weekly Market Commentary - Focus on {company['ticker']}",
            f"Q{random.randint(1,4)} Preview: {company['name']}",
            f"Conference Call Notes: {company['ticker']}",
        ])

        body_content = f"""
        <html><body>
        <p>Hi {INVESTOR_NAME},</p>
        <p>{random.choice([
            f"Following up on our recent discussion about {company['name']}.",
            f"Wanted to share our latest thoughts on {company['ticker']}.",
            f"Quick update on {company['sector']} sector dynamics.",
        ])}</p>

        <p>{random.choice([
            "Market conditions remain favorable for quality names.",
            "We continue to see attractive risk/reward in select positions.",
            "Recent volatility has created interesting entry points.",
        ])}</p>

        <p>Happy to discuss further.</p>

        <p>Best,<br>{analyst['name']}</p>
        </body></html>
        """

    # Create email object using model_construct to bypass validation
    email = OutlookEmail.model_construct(
        id=email_id,
        conversation_id=conversation_id,
        subject=subject,
        body=OutlookItemBody(
            content_type="HTML",
            content=body_content
        ),
        body_preview=body_content[:100].replace("<", "").replace(">", "")[:100],
        importance="normal" if category != "Earnings Alert" else "high",
        has_attachments=len(attachments) > 0,
        is_read=random.choice([True, False]),
        received_date_time=received_date,
        sent_date_time=sent_date,
        from_=OutlookRecipient(
            email_address=OutlookEmailAddress(
                address=analyst["email"],
                name=analyst["name"]
            )
        ),
        to_recipients=[
            OutlookRecipient(
                email_address=OutlookEmailAddress(
                    address=INVESTOR_EMAIL,
                    name=INVESTOR_NAME
                )
            )
        ],
        cc_recipients=[],
        categories=[category],
        attachments=attachments
    )

    return email, attachment_contents

# =============================================================================
# Main Generation
# =============================================================================

print("🏦 Generating 100 finance/investment emails...")
print("   Categories: Research Reports, Earnings Alerts, Financial Models, etc.")
print()

# Create output directory
output_dir = Path("finance_dataset")
output_dir.mkdir(exist_ok=True)

emails_data = []
total_pdf = 0
total_xlsx = 0
total_docx = 0

for i in range(100):
    email, attachment_contents = generate_finance_email(i+1, 100)

    # Count attachments by type
    for att, _ in attachment_contents:
        if att.content_type == "application/pdf":
            total_pdf += 1
        elif "spreadsheetml" in att.content_type:
            total_xlsx += 1
        elif "wordprocessingml" in att.content_type:
            total_docx += 1

    emails_data.append({
        "email": email,
        "attachment_contents": attachment_contents
    })

    if (i + 1) % 10 == 0:
        print(f"   Generated {i+1}/100 emails...")

print()
print("✅ Generation complete!")
print()

# =============================================================================
# Summary Statistics
# =============================================================================

print("📊 DATASET SUMMARY")
print("="*80)
print()

print(f"Total Emails: 100")
print(f"Date Range: {min(e['email'].received_date_time for e in emails_data).strftime('%Y-%m-%d')} to "
      f"{max(e['email'].received_date_time for e in emails_data).strftime('%Y-%m-%d')}")
print()

print("Attachments:")
print(f"  • PDF Research Reports: {total_pdf}")
print(f"  • Excel Financial Models: {total_xlsx}")
print(f"  • Word Investment Memos: {total_docx}")
print(f"  • Total Attachments: {total_pdf + total_xlsx + total_docx}")
print()

# Category breakdown
from collections import Counter
categories = [e['email'].categories[0] for e in emails_data if e['email'].categories]
category_counts = Counter(categories)

print("Email Categories:")
for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  • {cat}: {count}")
print()

# Company coverage
companies_mentioned = []
for e in emails_data:
    for company in COMPANIES:
        if company['ticker'] in e['email'].subject:
            companies_mentioned.append(company['ticker'])
company_counts = Counter(companies_mentioned)

print("Top 10 Companies Covered:")
for ticker, count in company_counts.most_common(10):
    company = next(c for c in COMPANIES if c['ticker'] == ticker)
    print(f"  • {ticker} ({company['name']}): {count} emails")
print()

# Save dataset metadata
import json

metadata = {
    "dataset_name": "Finance Investment Emails",
    "total_emails": 100,
    "generation_date": datetime.now().isoformat(),
    "date_range": {
        "start": min(e['email'].received_date_time for e in emails_data).isoformat(),
        "end": max(e['email'].received_date_time for e in emails_data).isoformat()
    },
    "attachments": {
        "pdf": total_pdf,
        "xlsx": total_xlsx,
        "docx": total_docx,
        "total": total_pdf + total_xlsx + total_docx
    },
    "categories": dict(category_counts),
    "companies": list(set(companies_mentioned)),
    "analysts": [a["name"] for a in ANALYSTS]
}

with open(output_dir / "dataset_metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

# Save emails as JSON
emails_json = []
for item in emails_data:
    email_dict = item["email"].model_dump(mode='json', by_alias=True)
    emails_json.append(email_dict)

with open(output_dir / "emails.json", "w") as f:
    json.dump(emails_json, f, indent=2)

# Save attachment files
att_dir = output_dir / "attachments"
att_dir.mkdir(exist_ok=True)

for item in emails_data:
    for att, content_bytes in item["attachment_contents"]:
        file_path = att_dir / att.name
        with open(file_path, "wb") as f:
            f.write(content_bytes)

print(f"💾 Dataset saved to: {output_dir}/")
print(f"   • emails.json - All email data")
print(f"   • attachments/ - {total_pdf + total_xlsx + total_docx} attachment files")
print(f"   • dataset_metadata.json - Dataset metadata")
print()

print("="*80)
print("✅ FINANCE DATASET GENERATION COMPLETE!")
print("="*80)
print()

print("Next steps:")
print("  1. Review generated emails in finance_dataset/emails.json")
print("  2. Index emails: python3 index_finance_dataset.py")
print("  3. Run performance tests with 100 real finance emails")
print()
