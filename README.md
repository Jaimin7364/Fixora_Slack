# Fixora Slack Bot

Slack bot for the Fixora IT Support System. Allows users to create and manage support tickets directly from Slack.

## Features

- `/ticket` - Create support tickets
- `/status` - Check ticket status
- `/mytickets` - View your tickets
- `/kb` - Search knowledge base
- Interactive buttons and modals
- App mentions support

## Setup

### 1. Install Dependencies

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file:

```env
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_SIGNING_SECRET=your-signing-secret
SLACK_APP_TOKEN=xapp-your-app-token  # For Socket Mode
BACKEND_API_URL=http://localhost:8000/api/v1
PORT=3000
```

### 3. Run the Bot

```bash
python app.py
```

## Development

### Project Structure

```
fixora-slack-bot/
├── app.py                      # Main application
├── handlers/
│   ├── ticket_handlers.py      # Ticket commands
│   ├── status_handlers.py      # Status commands
│   └── kb_handlers.py          # Knowledge base commands
├── services/
│   └── api_client.py           # Backend API client
├── .env                        # Environment variables
└── requirements.txt            # Dependencies
```

### Testing Commands

1. In Slack, type `/ticket My laptop won't start`
2. Check status with `/status TKT-2026-0001`
3. View your tickets with `/mytickets`
4. Search KB with `/kb printer setup`

## Deployment

For production, use Socket Mode (recommended) or deploy behind ngrok/reverse proxy for webhooks.

## Support

Contact: Jaimin Raval (Team Lead)
