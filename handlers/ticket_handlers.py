"""
Ticket-related Slack command handlers
Handles /ticket command and ticket creation
"""

import logging
from slack_bolt import App
from services.api_client import FixoraAPIClient

logger = logging.getLogger(__name__)


def register(app: App, api_client: FixoraAPIClient):
    """Register ticket-related handlers"""
    
    @app.command("/ticket")
    def handle_ticket_command(ack, command, client):
        """Handle /ticket slash command"""
        ack()
        
        user_id = command["user_id"]
        text = command.get("text", "").strip()
        
        if not text:
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text="❌ Please provide a description for your ticket.\n\n"
                     "Usage: `/ticket <description>`\n"
                     "Example: `/ticket My laptop won't start`"
            )
            return
        
        try:
            # Create ticket
            ticket = api_client.create_ticket(
                user_id=user_id,
                title=text[:100],  # Use first 100 chars as title
                description=text
            )
            
            # Format priority emoji
            priority_emoji = {
                "low": "🟢",
                "medium": "🟡",
                "high": "🟠",
                "urgent": "🔴"
            }.get(ticket.get("priority", "medium"), "⚪")
            
            # Send success message with action buttons
            client.chat_postMessage(
                channel=user_id,
                text=f"✅ Ticket Created Successfully!",
                blocks=[
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*✅ Ticket Created Successfully!*\n\n"
                                    f"*Ticket Number:* `{ticket['ticket_number']}`\n"
                                    f"*Priority:* {priority_emoji} {ticket['priority'].title()}\n"
                                    f"*Status:* {ticket['status'].replace('_', ' ').title()}\n"
                                    f"*Description:* {ticket['description'][:200]}"
                        }
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "text": {"type": "plain_text", "text": "View Details"},
                                "action_id": "view_ticket",
                                "value": str(ticket["id"])
                            },
                            {
                                "type": "button",
                                "text": {"type": "plain_text", "text": "Cancel Ticket"},
                                "style": "danger",
                                "action_id": "cancel_ticket",
                                "value": str(ticket["id"])
                            }
                        ]
                    }
                ]
            )
            
        except Exception as e:
            logger.error(f"Error creating ticket: {e}")
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text=f"❌ Failed to create ticket. Please try again or contact IT support."
            )
    
    @app.action("view_ticket")
    def handle_view_ticket(ack, body, client):
        """Handle view ticket button click"""
        ack()
        
        ticket_id = int(body["actions"][0]["value"])
        user_id = body["user"]["id"]
        
        try:
            ticket = api_client.get_ticket(ticket_id)
            
            # Show detailed modal
            client.views_open(
                trigger_id=body["trigger_id"],
                view={
                    "type": "modal",
                    "title": {"type": "plain_text", "text": "Ticket Details"},
                    "close": {"type": "plain_text", "text": "Close"},
                    "blocks": [
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": f"*Ticket Number:* `{ticket['ticket_number']}`\n"
                                        f"*Status:* {ticket['status'].replace('_', ' ').title()}\n"
                                        f"*Priority:* {ticket['priority'].title()}\n"
                                        f"*Category:* {ticket.get('category', 'Not classified').title()}\n"
                                        f"*Created:* {ticket['created_at'][:10]}"
                            }
                        },
                        {"type": "divider"},
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": f"*Description:*\n{ticket['description']}"
                            }
                        }
                    ]
                }
            )
        except Exception as e:
            logger.error(f"Error fetching ticket details: {e}")
    
    @app.action("cancel_ticket")
    def handle_cancel_ticket(ack, body, client):
        """Handle cancel ticket button click"""
        ack()
        
        ticket_id = int(body["actions"][0]["value"])
        
        try:
            api_client.update_ticket_status(ticket_id, "cancelled")
            
            client.chat_update(
                channel=body["channel"]["id"],
                ts=body["message"]["ts"],
                text="🚫 Ticket Cancelled",
                blocks=[
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "🚫 *Ticket Cancelled*\n\nThis ticket has been cancelled successfully."
                        }
                    }
                ]
            )
        except Exception as e:
            logger.error(f"Error cancelling ticket: {e}")
    
    @app.event("app_mention")
    def handle_app_mention(event, say, client):
        """Handle when bot is mentioned"""
        user_id = event["user"]
        text = event["text"]
        
        # Remove bot mention from text
        text = text.split(">", 1)[-1].strip()
        
        if not text:
            say(
                text="👋 Hi! I'm the Fixora IT Support bot.\n\n"
                     "Use `/ticket <description>` to create a support ticket!"
            )
            return
        
        # Create ticket from mention
        try:
            ticket = api_client.create_ticket(
                user_id=user_id,
                title=text[:100],
                description=text
            )
            
            say(
                text=f"✅ Ticket `{ticket['ticket_number']}` created!",
                thread_ts=event.get("thread_ts", event["ts"])
            )
        except Exception as e:
            logger.error(f"Error creating ticket from mention: {e}")
            say(
                text="❌ Sorry, I couldn't create your ticket. Please try `/ticket` command.",
                thread_ts=event.get("thread_ts", event["ts"])
            )
    
    @app.event("message")
    def handle_message_events(body, logger):
        """Handle direct messages to bot"""
        logger.debug(f"Received message: {body}")
