"""
Fixora Slack Bot - Main Application
Handles ticket creation, status checks, and KB searches via Slack
"""

import os
import logging
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv

from handlers import ticket_handlers, status_handlers, kb_handlers
# Using real API client - backend is ready!
from services.api_client import FixoraAPIClient
# from services.mock_api_client import MockFixoraAPIClient  # Use this for testing without backend

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Slack app
app = App(
    token=os.environ.get("SLACK_BOT_TOKEN"),
    signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
)

# Initialize API client - connects to FastAPI backend
api_client = FixoraAPIClient(os.environ.get("BACKEND_API_URL"))

# Register command handlers
ticket_handlers.register(app, api_client)
status_handlers.register(app, api_client)
kb_handlers.register(app, api_client)

# Home tab
@app.event("app_home_opened")
def update_home_tab(client, event, logger):
    """Display app home tab"""
    try:
        client.views_publish(
            user_id=event["user"],
            view={
                "type": "home",
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "*Welcome to Fixora IT Support* 🎯\n\nI can help you with IT support tickets!"
                        }
                    },
                    {"type": "divider"},
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "*Available Commands:*\n\n"
                                    "• `/ticket <description>` - Create a new ticket\n"
                                    "• `/status <ticket_number>` - Check ticket status\n"
                                    "• `/mytickets` - View your tickets\n"
                                    "• `/kb <search>` - Search knowledge base"
                        }
                    }
                ]
            }
        )
    except Exception as e:
        logger.error(f"Error publishing home tab: {e}")


if __name__ == "__main__":
    # For development with Socket Mode (recommended)
    # Get App-Level Token from Slack App settings
    socket_token = os.environ.get("SLACK_APP_TOKEN")
    
    if socket_token:
        logger.info("🚀 Starting Fixora Slack Bot in Socket Mode...")
        SocketModeHandler(app, socket_token).start()
    else:
        # For production with HTTP
        logger.info("🚀 Starting Fixora Slack Bot on port 3000...")
        app.start(port=int(os.environ.get("PORT", 3000)))
