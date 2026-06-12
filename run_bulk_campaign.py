import pandas as pd
import csv
import smtplib
import ssl
import time
import random
import os
import datetime
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# --- CONFIGURATION ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SMTP_USER = "pjohnsonwrites@gmail.com"
SMTP_PASS = "tpeu lusm thnt jmzb"
SENDER_EMAIL = "smugo@globalvillagepublishers.co.ke"
SENDER_NAME = "Simon Mugo"

# Global CCs
GLOBAL_CC_EMAILS = ["globalvillagepublishers@gmail.com", "smugo2016@gmail.com"]

EXCEL_PATH = r"C:\Users\Convenience\Downloads\Telegram Desktop\GVP docs\Projects\Quickmart\Supplier Contacts.xlsx"
ATTACHMENTS_DIR = r"C:\Users\Convenience\Downloads\Telegram Desktop\GVP docs\Projects\Quickmart\Letters"
LOG_PATH = r"C:\Users\Convenience\email_campaign_log.csv"

START_TIME = "08:00" # HH:MM format
SUBJECT = "Quickmart @ 20 Commemorative Book Partnership"

TEMPLATE = """Dear {salutation},

I hope this email finds you well.

Global Village Publishers (E.A.) Ltd (GVP) has been appointed as the official printing partner for the Quickmart @ 20 book. This landmark coffee table book celebrates Quickmart’s 20-year journey and honors the key suppliers and partners who have been integral to their success.

As a valued partner, {company_name} is invited to feature in this prestigious, long-shelf-life publication. I have attached your official invitation letter that outlines the available branding and feature packages.

I will follow up with you in the next few days to discuss how we can best highlight your brand. Alternatively, please feel free to reach out to me or my team directly to secure your booking space.

Thank you for your time and continued partnership.

Sincerely,

Simon Mugo
Commercial Director
Global Village Publishers (E.A.) Ltd
0722 787 345 | smugo@globalvillagepublishers.co.ke"""

# --- LOGIC ---

def clean_email(val):
    val = str(val).strip()
    if "@" in val:
        match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', val)
        if match:
            return match.group(0)
    return None

def select_recipients_hierarchical(row):
    emails_found = {
        "md": clean_email(row['Emails']),
        "marketing": clean_email(row['Unnamed: 2']),
        "sales": clean_email(row['Unnamed: 3'])
    }
    
    primary = None
    ccs = []
    
    if emails_found["md"]:
        primary = emails_found["md"]
    elif emails_found["marketing"]:
        primary = emails_found["marketing"]
    elif emails_found["sales"]:
        primary = emails_found["sales"]
        
    all_client_emails = [e for e in emails_found.values() if e and e != primary]
    
    seen = {primary} if primary else set()
    for e in all_client_emails + GLOBAL_CC_EMAILS:
        if e and e not in seen:
            ccs.append(e)
            seen.add(e)
            
    return primary, ccs

def extract_name_from_email(email):
    if not email: return "Team"
    
    prefix = email.split('@')[0].lower()
    
    # Generic prefixes that should stay as 'Team'
    generic = ['ceo', 'md', 'marketing', 'sales', 'info', 'admin', 'office', 'contact', 'team', 'support', 'help', 'finance', 'commercial', 'brand', 'gm', 'boss']
    if prefix in generic:
        return "Team"
    
    # Handle first.last or first_last
    parts = re.split(r'[._]', prefix)
    if parts:
        name = parts[0]
        # If the name is too short (e.g., initials) or numeric, use Team
        if len(name) < 2 or name.isdigit():
            return "Team"
        return name.title()
    
    return "Team"

def clean_salutation(company, primary_email):
    company_upper = str(company).upper()
    # Specific override for Fresha (#20)
    if "GITHUNGURI" in company_upper or "FRESHA" in company_upper:
        return "JKiriga"
    
    # Extract name from the primary email prefix
    return extract_name_from_email(primary_email)

def find_attachment(company_name):
    if not os.path.exists(ATTACHMENTS_DIR): return None
    files = os.listdir(ATTACHMENTS_DIR)
    
    def clean_text(text):
        text = str(text).lower()
        text = re.sub(r'\(.*?\)', '', text)
        text = text.replace("ltd", "").replace("limited", "").replace("kenya", "").replace("(ea)", "").replace("(k)", "").replace(".", "").replace(",", "").replace("-", " ")
        return " ".join(text.split())

    clean_comp = clean_text(company_name)
    keywords = clean_comp.split()[:2]
    if not keywords: return None
    
    for f in files:
        f_clean = clean_text(f)
        if all(k in f_clean for k in keywords):
            return os.path.join(ATTACHMENTS_DIR, f)
    for f in files:
        if keywords[0] in clean_text(f):
            return os.path.join(ATTACHMENTS_DIR, f)
    return None

def send_email_actual(to_email, cc_list, salutation, company_name, attachment_path):
    msg = MIMEMultipart()
    msg['From'] = f"{SENDER_NAME} <{SENDER_EMAIL}>"
    msg['To'] = to_email
    if cc_list:
        msg['Cc'] = ", ".join(cc_list)
    msg['Subject'] = SUBJECT
    msg['X-Campaign-ID'] = 'Quickmart-2026'

    body = TEMPLATE.format(salutation=salutation, company_name=company_name)
    msg.attach(MIMEText(body, 'plain'))

    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={os.path.basename(attachment_path)}",
            )
            msg.attach(part)
    else:
        return False, "Attachment Missing"

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return True, "Sent"
    except Exception as e:
        return False, str(e)

def wait_until_start():
    now = datetime.datetime.now()
    target = now.replace(hour=int(START_TIME.split(':')[0]), minute=int(START_TIME.split(':')[1]), second=0, microsecond=0)
    if now > target:
        return
    diff = (target - now).total_seconds()
    print(f"Waiting {diff/60:.1f} minutes until {START_TIME} AM...")
    time.sleep(diff)

def main(is_preview=True):
    df = pd.read_excel(EXCEL_PATH)
    df = df.iloc[1:].reset_index(drop=True)
    
    clients = []
    for _, row in df.iterrows():
        company = row['Unnamed: 0']
        if pd.isna(company) or str(company).strip() == "Row Labels":
            continue
            
        primary, ccs = select_recipients_hierarchical(row)
        clients.append({
            "company": company,
            "salutation": clean_salutation(company, primary),
            "to_email": primary,
            "cc_emails": ccs,
            "att_path": find_attachment(company)
        })

    if is_preview:
        print(f"{'#':<3} | {'Company':<25} | {'Salutation':<10} | {'To':<25} | {'CCs'}")
        print("-" * 120)
        for i, c in enumerate(clients):
            status = "READY" if (c['att_path'] and c['to_email']) else "MISSING"
            comp = str(c['company'])[:23] + ".." if len(str(c['company'])) > 25 else str(c['company'])
            to_disp = (c['to_email'][:23] + "..") if (c['to_email'] and len(c['to_email']) > 25) else (c['to_email'] or "NONE")
            cc_str = f"({len(c['cc_emails'])}) " + ", ".join([e.split('@')[0] for e in c['cc_emails'][:2]]) + ("..." if len(c['cc_emails']) > 2 else "")
            print(f"{i+1:<3} | {comp:<25} | {c['salutation']:<10} | {to_disp:<25} | {cc_str:<30} | {status}")
        return

    # REAL SENDING LOGIC
    wait_until_start()
    
    # Check log for already sent (to avoid duplicates if restarting)
    sent_companies = set()
    sent_emails = set()
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader, None) # Skip header
                for row in reader:
                    if row and len(row) >= 5 and row[4] == "SUCCESS":
                        sent_companies.add(row[1].strip().upper())
                        sent_emails.add(row[2].strip().lower())
        except Exception as e:
            print(f"Warning: Could not read log for duplicate check: {e}")

    with open(LOG_PATH, 'a', newline='', encoding='utf-8') as logfile:
        log_writer = csv.writer(logfile)
        if os.path.exists(LOG_PATH) and os.stat(LOG_PATH).st_size == 0:
            log_writer.writerow(["Timestamp", "Company", "Primary Email", "CC List", "Status", "Details"])

        for i, c in enumerate(clients):
            if not c['att_path'] or not c['to_email']:
                continue
            
            comp_key = str(c['company']).strip().upper()
            email_key = str(c['to_email']).strip().lower()

            if comp_key in sent_companies or email_key in sent_emails:
                if not is_preview:
                    print(f"Skipping {c['company']} - already successfully sent.")
                continue

            if is_preview:
                continue # Just calculating ready status in preview mode
            success, details = send_email_actual(c['to_email'], c['cc_emails'], c['salutation'], c['company'], c['att_path'])
            
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_writer.writerow([timestamp, c['company'], c['to_email'], ", ".join(c['cc_emails']), "SUCCESS" if success else "FAILED", details])
            logfile.flush()

            if success:
                print(f"  Done (Salutation: Dear {c['salutation']}). Waiting 60s...")
                time.sleep(60)
            else:
                print(f"  FAILED: {details}")

if __name__ == "__main__":
    import sys
    preview_only = "--start" not in sys.argv
    main(is_preview=preview_only)
