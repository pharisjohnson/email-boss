import os
import json

# Central Configuration
config = {
    "smtp_user": "pjohnsonwrites@gmail.com",
    "smtp_pass": "tpeu lusm thnt jmzb",
    "sender_email": "smugo@globalvillagepublishers.co.ke",
    "sender_name": "Simon Mugo",
    "log_path": "email_campaign_log.csv"
}

def save_config(config_data):
    with open("campaign_config.json", "w") as f:
        json.dump(config_data, f, indent=4)

def load_config():
    if not os.path.exists("campaign_config.json"):
        save_config(config)
        return config
    with open("campaign_config.json", "r") as f:
        return json.load(f)

# Module: Bounce Monitoring
def get_bounced_emails_for_campaign(config_data):
    # Logic from monitor_bounces.py, adapted to take config
    pass

# Module: Response Tracking
def get_responses_for_campaign(campaign_id, config_data):
    # Logic from track_responses.py, adapted to take config
    pass

# Module: Sending
def send_campaign(excel_path, attachments_dir, subject, template, config_data):
    # Core logic from run_bulk_campaign.py, adapted to use config
    pass
