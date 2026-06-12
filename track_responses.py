import imaplib
import email
import csv
import os

# --- CONFIGURATION ---
SMTP_USER = "pjohnsonwrites@gmail.com"
SMTP_PASS = "tpeu lusm thnt jmzb"
LOG_PATH = r"C:\Users\Convenience\email_campaign_log.csv"

def get_responses():
    responses = []
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(SMTP_USER, SMTP_PASS)
        mail.select("inbox")

        # Search for unread messages that are replies (have "Re:" in subject or our campaign header)
        _, search_data = mail.search(None, '(UNSEEN)')
        
        for num in search_data[0].split():
            _, data = mail.fetch(num, "(RFC822)")
            msg = email.message_from_bytes(data[0][1])
            
            subject = email.header.decode_header(msg.get("Subject", ""))[0][0]
            if isinstance(subject, bytes): subject = subject.decode()
            
            campaign_id = msg.get("X-Campaign-ID", "")
            
            # Check if this is a reply to our campaign
            if "Re:" in subject or campaign_id == 'Quickmart-2026':
                sender = email.utils.parseaddr(msg.get("From"))[1]
                responses.append({"sender": sender, "subject": subject})
        
        mail.logout()
    except Exception as e:
        print(f"Error checking responses: {e}")
    return responses

if __name__ == "__main__":
    new_responses = get_responses()
    if new_responses:
        print("New potential responses found:")
        for r in new_responses:
            print(f" - From: {r['sender']} | Subject: {r['subject']}")
    else:
        print("No new responses found.")
