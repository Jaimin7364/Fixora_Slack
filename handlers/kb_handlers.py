"""
Knowledge Base Slack command handlers
Handles /kb command for searching knowledge base
"""

import logging
from slack_bolt import App
from services.api_client import FixoraAPIClient

logger = logging.getLogger(__name__)


def register(app: App, api_client: FixoraAPIClient):
    """Register KB-related handlers"""
    
    @app.command("/kb")
    def handle_kb_command(ack, command, client):
        """Handle /kb slash command"""
        ack()
        
        user_id = command["user_id"]
        query = command.get("text", "").strip()
        
        if not query:
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text="❌ Please provide a search query.\n\n"
                     "Usage: `/kb <search term>`\n"
                     "Example: `/kb printer setup`"
            )
            return
        
        try:
            results = api_client.search_kb(query)
            
            if not results:
                client.chat_postEphemeral(
                    channel=command["channel_id"],
                    user=user_id,
                    text=f"🔍 No results found for *\"{query}\"*\n\n"
                         "Try different keywords or create a ticket with `/ticket`"
                )
                return
            
            # Build results
            blocks = [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"🔍 *Knowledge Base Results for \"{query}\"*\n"
                                f"Found {len(results)} article(s)"
                    }
                },
                {"type": "divider"}
            ]
            
            for article in results[:5]:  # Show max 5 results
                blocks.append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{article['title']}*\n"
                                f"_{article['category'].title()}_ • "
                                f"👁 {article.get('view_count', 0)} views • "
                                f"👍 {article.get('helpful_count', 0)} helpful\n\n"
                                f"{article['answer'][:200]}..."
                    }
                })
                
                blocks.append({
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "View Full Article"},
                            "action_id": "view_kb_article",
                            "value": str(article["id"])
                        },
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "👍 Helpful"},
                            "action_id": "mark_kb_helpful",
                            "value": str(article["id"])
                        }
                    ]
                })
                
                blocks.append({"type": "divider"})
            
            if len(results) > 5:
                blocks.append({
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"_Showing 5 of {len(results)} results_"
                        }
                    ]
                })
            
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Still need help? Create a ticket with `/ticket`"
                }
            })
            
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                blocks=blocks
            )
            
        except Exception as e:
            logger.error(f"Error searching KB: {e}")
            client.chat_postEphemeral(
                channel=command["channel_id"],
                user=user_id,
                text="❌ Error searching knowledge base. Please try again."
            )
    
    @app.action("view_kb_article")
    def handle_view_kb_article(ack, body, client):
        """Handle view KB article button click"""
        ack()
        
        # For now, just acknowledge
        # You can implement full article view in a modal
        client.chat_postMessage(
            channel=body["user"]["id"],
            text="📄 Full article view coming soon! For now, the preview shows the main information."
        )
    
    @app.action("mark_kb_helpful")
    def handle_mark_helpful(ack, body, client):
        """Handle mark helpful button click"""
        ack()
        
        article_id = int(body["actions"][0]["value"])
        
        # Update the message to show it was marked helpful
        client.chat_postMessage(
            channel=body["user"]["id"],
            text="✅ Thank you! Your feedback helps us improve our knowledge base."
        )
