import imaplib
import email
import csv
import os
import re

# --- CONFIGURATION ---
SMTP_USER = "pjohnsonwrites@gmail.com"
SMTP_PASS = "tpeu lusm thnt jmzb"
LOG_PATH = r"C:\Users\Convenience\email_campaign_log.csv"

def get_bounced_emails():
    bounced = []
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(SMTP_USER, SMTP_PASS)
        
        # Get all folders
        _, folders = mail.list()
        
        # Keywords that signify a bounce
        keywords = ['undelivered', 'delivery failure', 'address not found', 'blocked', 'rejected', 'failure notice']
        
        for folder_bytes in folders:
            folder_name = folder_bytes.decode().split(' "/" ')[-1].strip('"')
            print(f"Checking folder: {folder_name}...")
            mail.select(f'"{folder_name}"')
            
            # Search for messages containing bounce keywords in subject or body
            for kw in keywords:
                _, search_data = mail.search(None, f'(TEXT "{kw}")')
                
                for num in search_data[0].split():
                    _, data = mail.fetch(num, "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM)])")
                    msg = email.message_from_bytes(data[0][1])
                    
                    subject = msg.get("Subject", "")
                    sender = msg.get("From", "")
                    
                    print(f"  Found potential bounce: Subject: {subject} | From: {sender}")
                    
                    # Fetch body to extract the email
                    _, body_data = mail.fetch(num, "(RFC822)")
                    body_msg = email.message_from_bytes(body_data[0][1])
                    
                    body = ""
                    if body_msg.is_multipart():
                        for part in body_msg.walk():
                            if part.get_content_type() == "text/plain":
                                body += part.get_payload(decode=True).decode(errors='ignore')
                    else:
                        body = body_msg.get_payload(decode=True).decode(errors='ignore')
                        
                    match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', body)
                    if match:
                        found_email = match.group(0).lower()
                        print(f"    Extracted email: {found_email}")
                        bounced.append(found_email)
        
        mail.logout()
    except Exception as e:
        print(f"Error: {e}")
    return set(bounced)

def update_log_with_bounces(bounced_emails):
    if not os.path.exists(LOG_PATH):
        print("Log file not found.")
        return

    rows = []
    updated_count = 0
    with open(LOG_PATH, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows.append(header)
        for row in reader:
            if row and len(row) > 2 and row[2].strip().lower() in bounced_emails and row[4] == "SUCCESS":
                row[4] = "BOUNCED"
                row[5] = "Detected by expanded monitor_bounces.py"
                updated_count += 1
            rows.append(row)

    # Get set of all emails in the campaign log to validate bounces
    campaign_emails = set()
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if len(row) > 2:
                    campaign_emails.add(row[2].strip().lower())

    if updated_count > 0:
        with open(LOG_PATH, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(rows)
        print(f"Updated {updated_count} rows as BOUNCED.")
    else:
        print("No new bounces detected.")

if __name__ == "__main__":
    # Filter bounces against known campaign emails
    all_bounces = get_bounced_emails()
    campaign_emails = set()
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if len(row) > 2:
                    campaign_emails.add(row[2].strip().lower())
    campaign_bounces = [e for e in all_bounces if e in campaign_emails]
    update_log_with_bounces(set(campaign_bounces))
