# Auto-Invoice Generator & Emailer

A system for automatically generating PDF invoices from Excel sales data and sending them to clients via SMTP.

## 🚀 Tech Stack
* **Python 3.12**
* **ReportLab** (programmatic PDF document generation using styles and tables)
* **openpyxl** (parsing invoice details and customer data from Excel)
* **smtplib / email** (composing and sending emails with attachments via SSL/TLS)

## ⚡ Features
* **Professional Invoice Design:** Tailored PDF layout featuring logo support, product tables, taxes, totals, and payment bank details.
* **Email Automation:** Automatically extracts client emails from the spreadsheet, creates personalized email templates, and attaches the corresponding PDF invoice.
* **Built-in Demo Generator:** Generates a mock `orders_demo.xlsx` file on first run for instant testing and out-of-the-box demonstration.

## 🛠 Installation & Setup

1. **Navigate to the project directory:**
   ```bash
   cd portfolio_projects/3_invoice_generator
   ```

2. **Install dependencies:**
   ```bash
   py -3.12 -m pip install -r requirements.txt
   ```

3. **(Optional) Configure SMTP Server:**
   * Provide your SMTP credentials in environment variables or configuration files.
   * If credentials are not provided, the script runs in demo mode, generating PDFs locally without sending them to real SMTP servers.

4. **Run the script:**
   ```bash
   py -3.12 main.py
   ```

5. **Results:**
   * The script creates `orders_demo.xlsx` if it does not exist.
   * Generates a directory `invoices/` containing files like `invoice_2026-0001.pdf`.
   * Attempts to email those invoices to the respective client addresses.
