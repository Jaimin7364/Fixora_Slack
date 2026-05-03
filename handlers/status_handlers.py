"""
Status-related Slack command handlers
Handles /status and /mytickets commands
"""

import logging
from slack_bolt import App
from services.api_client import FixoraAPIClient

logger = logging.getLogger(__name__)


def register(app: App, api_client: FixoraAPIClient):
    """Register status-related handlers"""
    def _handle_status(ack, command, client, usage_hint: str):
        ack()

        user_id = command["user_id"]
        ticket_number = command.get("text", "").strip().strip("`")

        if not ticket_number:
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text="❌ Please provide a ticket number.\n\n"
                     f"Usage: `{usage_hint} TKT-2026-0001`"
            )
            return

        try:
            ticket = api_client.get_ticket_by_number(ticket_number)

            if not ticket:
                client.chat_postEphemeral(
                    channel=command["channel_id"],
                    user=user_id,
                    text=f"❌ Ticket `{ticket_number}` not found."
                )
                return

            # Format status emoji
            status_emoji = {
                "open": "🔵",
                "in_progress": "🟡",
                "waiting_on_user": "🟠",
                "resolved": "🟢",
                "closed": "⚫",
                "cancelled": "🔴"
            }.get(ticket["status"], "⚪")

            updated_at = ticket.get("updated_at") or ticket.get("created_at")
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                blocks=[
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Ticket Status*\n\n"
                                    f"*Number:* `{ticket['ticket_number']}`\n"
                                    f"*Status:* {status_emoji} {ticket['status'].replace('_', ' ').title()}\n"
                                    f"*Priority:* {ticket['priority'].title()}\n"
                                    f"*Category:* {ticket.get('category', 'Not classified').title()}\n"
                                    f"*Created:* {ticket['created_at'][:10]}\n"
                                    f"*Last Updated:* {updated_at[:10]}"
                        }
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Description:*\n{ticket['description'][:200]}"
                        }
                    }
                ]
            )

        except Exception as e:
            logger.error(f"Error fetching ticket status: {e}")
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text="❌ Error fetching ticket status. Please try again."
            )

    @app.command("/ticketstatus")
    def handle_ticketstatus_command(ack, command, client):
        """Handle /ticketstatus slash command"""
        _handle_status(ack, command, client, "/ticketstatus")

    @app.command("/status")
    def handle_status_command(ack, command, client):
        """Handle /status slash command"""
        _handle_status(ack, command, client, "/status")
    
    @app.command("/mytickets")
    def handle_mytickets_command(ack, command, client):
        """Handle /mytickets slash command"""
        ack()
        
        user_id = command["user_id"]
        
        try:
            tickets = api_client.get_user_tickets(user_id)
            
            if not tickets:
                client.chat_postEphemeral(
                    channel=command["channel_id"],
                    user=user_id,
                    text="📋 You don't have any tickets yet.\n\n"
                         "Create one with `/ticket <description>`"
                )
                return
            
            # Build ticket list
            blocks = [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Your Tickets* ({len(tickets)} total)"
                    }
                },
                {"type": "divider"}
            ]
            
            for ticket in tickets[:10]:  # Show max 10 tickets
                status_emoji = {
                    "open": "🔵",
                    "in_progress": "🟡",
                    "waiting_on_user": "🟠",
                    "resolved": "🟢",
                    "closed": "⚫",
                    "cancelled": "🔴"
                }.get(ticket["status"], "⚪")
                
                blocks.append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{ticket['ticket_number']}* - {status_emoji} {ticket['status'].replace('_', ' ').title()}\n"
                                f"{ticket['title'][:100]}\n"
                                f"_Created: {ticket['created_at'][:10]}_"
                    },
                    "accessory": {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "View"},
                        "action_id": "view_ticket",
                        "value": str(ticket["id"])
                    }
                })
            
            if len(tickets) > 10:
                blocks.append({
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"_Showing 10 of {len(tickets)} tickets_"
                        }
                    ]
                })
            
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                blocks=blocks
            )
            
        except Exception as e:
            logger.error(f"Error fetching user tickets: {e}")
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text="❌ Error fetching your tickets. Please try again."
            )
