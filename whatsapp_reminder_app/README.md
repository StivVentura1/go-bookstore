# WhatsApp Reminder App

This is a simple desktop application to send WhatsApp reminders via Twilio from a CSV file.

## Prerequisites

- Python 3.12+
- A Twilio account with WhatsApp Sandbox enabled.
- Twilio Account SID and Auth Token.

## Installation

1. Navigate to the application directory:
   ```bash
   cd whatsapp_reminder_app
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

To start the application, run:
```bash
python3 app.py
```

*Note: If you are in an environment without a display (like some remote servers), you might need `xvfb-run`.*

### How to use:
1. Enter your **Twilio Account SID**, **Auth Token**, and **Twilio WhatsApp Number**.
2. Click **Save Config** to store these locally.
3. Click **Select CSV File** and choose your CSV (ensure it has `name`, `number`, and `date` columns).
4. Edit the **Message Template** if needed.
5. Enter the **Date** for which you want to send reminders.
6. Click **Send Reminders**.

## Testing

To run the automated tests, use:
```bash
python3 test_logic.py
```

## CSV Format
The CSV should have the following headers (at minimum):
- `name`: Recipient's name.
- `number`: Recipient's phone number (with country code).
- `date`: Reminder date in YYYY-MM-DD format.

Example:
```csv
name,lastname,age,number,date,date_last_news,date_last_buy
John,Doe,30,+1234567890,2025-05-20,2025-01-01,2024-12-01
```
