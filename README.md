# Email Campaign Toolkit

A modular, reusable toolkit for managing bulk email campaigns, delivery monitoring, and response tracking.

## Components

- `email_toolkit.py`: Centralized configuration manager.
- `run_bulk_campaign.py`: Sends bulk emails with campaign-specific tracking headers.
- `monitor_bounces.py`: Automatically identifies and logs bounced emails from campaign logs.
- `track_responses.py`: Monitors incoming inbox replies for active campaigns.
- `campaign_config.json`: Persistent configuration for SMTP and file paths.

## Setup

1. Configure `campaign_config.json` with your SMTP details.
2. Ensure your campaign data is in the specified Excel format.

## Usage

### Sending a Campaign
```bash
python run_bulk_campaign.py --start
```

### Monitoring Bounces
```bash
python monitor_bounces.py
```

### Tracking Responses
```bash
python track_responses.py
```
