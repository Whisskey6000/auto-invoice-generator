import os
import sys
import logging
import pandas as pd
from datetime import datetime, timedelta
from pdf_builder import build_invoice_pdf
from mailer import send_invoice_email

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

OUTPUT_DIR = "invoices"
DEMO_EXCEL = "orders_demo.xlsx"

def generate_demo_data():
    """Generates a demo Excel file for invoice generator testing"""
    logger.info(f"Creating demo data file: {DEMO_EXCEL}...")
    
    demo_orders = [
        {
            "invoice_number": "2026-0001",
            "client_name": "John Doe",
            "client_email": "john.doe@example.com",
            "client_phone": "+1-555-0199",
            "item_description": "Engine Diagnostics & Oil Change",
            "qty": 1,
            "price": 120.00
        },
        {
            "invoice_number": "2026-0002",
            "client_name": "Jane Smith",
            "client_email": "jane.smith@example.com",
            "client_phone": "+1-555-0144",
            "item_description": "Brake Pads Replacement (Front)",
            "qty": 2,
            "price": 85.00
        },
        {
            "invoice_number": "2026-0003",
            "client_name": "Mark Miller",
            "client_email": "mark.miller@example.com",
            "client_phone": "+1-555-0177",
            "item_description": "Premium Detailing & Paint Protection",
            "qty": 1,
            "price": 350.00
        }
    ]
    
    df = pd.DataFrame(demo_orders)
    df.to_excel(DEMO_EXCEL, index=False)
    logger.info(f"Demo file saved successfully: {DEMO_EXCEL}")

def main():
    logger.info("=== Starting Auto-Invoice Generator ===")
    
    # 1. Generate demo Excel file if not exists
    if not os.path.exists(DEMO_EXCEL):
        generate_demo_data()
        
    try:
        # Read Excel data
        logger.info(f"Reading file {DEMO_EXCEL}...")
        df = pd.read_excel(DEMO_EXCEL)
        
        # Create output directory for PDF files
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        # SMTP configuration from environment variables
        smtp_config = {
            "server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
            "port": os.getenv("SMTP_PORT", 587),
            "user": os.getenv("SMTP_USER", ""),
            "password": os.getenv("SMTP_PASSWORD", "")
        }
        
        today_str = datetime.now().strftime("%Y-%m-%d")
        due_date_str = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
        
        for idx, row in df.iterrows():
            inv_num = str(row['invoice_number'])
            client_name = str(row['client_name'])
            client_email = str(row['client_email'])
            client_phone = str(row['client_phone'])
            
            logger.info(f"Processing invoice #{inv_num} for {client_name}...")
            
            # Prepare invoice data structure
            invoice_data = {
                "invoice_number": inv_num,
                "client_name": client_name,
                "client_email": client_email,
                "client_phone": client_phone if client_phone != "nan" else "Not specified",
                "date": today_str,
                "due_date": due_date_str,
                "tax_rate": 0.10, # 10% VAT
                "items": [
                    {
                        "description": str(row['item_description']),
                        "qty": int(row['qty']),
                        "price": float(row['price'])
                    }
                ]
            }
            
            # Generate PDF invoice
            pdf_filename = f"invoice_{inv_num}.pdf"
            pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)
            
            build_success = build_invoice_pdf(invoice_data, pdf_path)
            
            if build_success:
                logger.info(f"Invoice PDF generated successfully: {pdf_path}")
                # Send email with attachment
                send_invoice_email(smtp_config, client_email, inv_num, pdf_path)
            else:
                logger.error(f"Failed to generate PDF for invoice #{inv_num}")
                
        logger.info(f"All invoices processed. Output directory: '{OUTPUT_DIR}/'")
        
    except Exception as e:
        logger.error(f"Critical error occurred: {e}", exc_info=True)

if __name__ == "__main__":
    main()
