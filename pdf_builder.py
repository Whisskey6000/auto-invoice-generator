import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def build_invoice_pdf(invoice_data: dict, filepath: str):
    """Generates a professional PDF invoice using ReportLab"""
    # Create document template
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    story = []
    
    # Configure styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1F497D'), # Corporate Blue
        spaceAfter=15
    )
    
    bold_style = ParagraphStyle(
        'InvoiceBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12
    )
    
    regular_style = ParagraphStyle(
        'InvoiceRegular',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14
    )
    
    right_bold_style = ParagraphStyle(
        'InvoiceRightBold',
        parent=bold_style,
        alignment=2 # Right align
    )
    
    right_regular_style = ParagraphStyle(
        'InvoiceRightRegular',
        parent=regular_style,
        alignment=2 # Right align
    )

    # 1. Header (Company details and invoice title)
    company_info = """
    <b>AUTOTECH SOLUTIONS LTD.</b><br/>
    77 Al-Farabi Ave, Almaty, Kazakhstan<br/>
    Phone: +7 (700) 123-45-67<br/>
    Email: billing@autotech.kz
    """
    
    header_data = [
        [Paragraph(company_info, regular_style), Paragraph("INVOICE", title_style)]
    ]
    
    header_table = Table(header_data, colWidths=[300, 230])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ALIGN', (1,0), (1,0), 'RIGHT'),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 20))
    
    # 2. Invoice Metadata and Billing info
    invoice_details = f"""
    <b>Invoice #:</b> {invoice_data.get('invoice_number', '1001')}<br/>
    <b>Date:</b> {invoice_data.get('date', '2026-05-21')}<br/>
    <b>Due Date:</b> {invoice_data.get('due_date', '2026-06-04')}<br/>
    """
    
    client_info = f"""
    <b>BILL TO:</b><br/>
    {invoice_data.get('client_name', 'Client Name')}<br/>
    Email: {invoice_data.get('client_email', 'client@example.com')}<br/>
    Phone: {invoice_data.get('client_phone', 'Not specified')}
    """
    
    details_data = [
        [Paragraph(client_info, regular_style), Paragraph(invoice_details, regular_style)]
    ]
    
    details_table = Table(details_data, colWidths=[300, 230])
    details_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(details_table)
    story.append(Spacer(1, 30))
    
    # 3. Items and Pricing Table
    table_data = [
        [
            Paragraph("<b>Description</b>", bold_style), 
            Paragraph("<b>Qty</b>", right_bold_style), 
            Paragraph("<b>Unit Price</b>", right_bold_style), 
            Paragraph("<b>Amount</b>", right_bold_style)
        ]
    ]
    
    subtotal = 0
    items = invoice_data.get('items', [])
    for item in items:
        desc = item.get('description', '')
        qty = item.get('qty', 1)
        price = item.get('price', 0)
        amount = qty * price
        subtotal += amount
        
        table_data.append([
            Paragraph(desc, regular_style),
            Paragraph(str(qty), right_regular_style),
            Paragraph(f"${price:,.2f}", right_regular_style),
            Paragraph(f"${amount:,.2f}", right_regular_style)
        ])
        
    # Totals calculation
    tax_rate = invoice_data.get('tax_rate', 0.10) # 10% VAT
    tax_amount = subtotal * tax_rate
    total_amount = subtotal + tax_amount
    
    table_data.append(["", "", Paragraph("Subtotal:", right_bold_style), Paragraph(f"${subtotal:,.2f}", right_regular_style)])
    table_data.append(["", "", Paragraph(f"Tax ({tax_rate*100:.0f}%):", right_bold_style), Paragraph(f"${tax_amount:,.2f}", right_regular_style)])
    table_data.append(["", "", Paragraph("Total Due:", right_bold_style), Paragraph(f"${total_amount:,.2f}", bold_style)])
    
    # Style items table
    item_table = Table(table_data, colWidths=[280, 50, 100, 100])
    item_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW', (0,0), (-1,0), 1.5, colors.HexColor('#1F497D')), # Blue header line
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('TOPPADDING', (0,0), (-1,0), 8),
        # Inter-row borders
        ('LINEBELOW', (0,1), (-1, len(items)), 0.5, colors.HexColor('#E0E0E0')),
        ('TOPPADDING', (0,1), (-1, len(items)), 8),
        ('BOTTOMPADDING', (0,1), (-1, len(items)), 8),
        # Totals area styling
        ('TOPPADDING', (2, len(items)+1), (-1, -1), 6),
        ('BOTTOMPADDING', (2, len(items)+1), (-1, -1), 6),
        ('LINEABOVE', (2, -1), (3, -1), 1.5, colors.HexColor('#1F497D')), # Double total line
    ]))
    
    story.append(item_table)
    story.append(Spacer(1, 40))
    
    # 4. Payment instructions & footer
    payment_info = """
    <b>PAYMENT INSTRUCTIONS:</b><br/>
    Please send payment via bank transfer to:<br/>
    <b>Bank:</b> Kaspi Bank JSC<br/>
    <b>IBAN:</b> KZ123456789012345678<br/>
    <b>BIC:</b> KASPKZ22<br/>
    <i>* Please include Invoice Number in the payment reference.</i>
    """
    story.append(Paragraph(payment_info, regular_style))
    story.append(Spacer(1, 40))
    
    thank_you = """
    <font color="#1F497D"><b>Thank you for your business!</b></font>
    """
    story.append(Paragraph(thank_you, ParagraphStyle('ThankYou', parent=regular_style, alignment=1)))
    
    # Build document
    doc.build(story)
    return True
