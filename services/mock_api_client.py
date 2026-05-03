"""
Mock API Client for Testing Without Backend
Use this for testing Slack bot features before backend is ready
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
import random

logger = logging.getLogger(__name__)


class MockFixoraAPIClient:
    """Mock client that simulates backend responses"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self._tickets = {}  # In-memory storage
        self._ticket_counter = 1
        logger.info("🧪 Using MOCK API Client (Backend not required)")
    
    def create_ticket(self, user_id: str, title: str, description: str) -> Dict:
        """Create a mock ticket"""
        ticket_id = self._ticket_counter
        self._ticket_counter += 1
        
        ticket = {
            "id": ticket_id,
            "ticket_number": f"TKT-2026-{ticket_id:04d}",
            "title": title,
            "description": description,
            "user_id": 1,
            "category": random.choice(["hardware", "software", "network", "access"]),
            "priority": random.choice(["low", "medium", "high", "urgent"]),
            "status": "open",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self._tickets[ticket_id] = ticket
        logger.info(f"✅ Mock ticket created: {ticket['ticket_number']}")
        return ticket
    
    def get_ticket(self, ticket_id: int) -> Dict:
        """Get mock ticket details"""
        if ticket_id in self._tickets:
            return self._tickets[ticket_id]
        
        # Return a sample ticket if not found
        return {
            "id": ticket_id,
            "ticket_number": f"TKT-2026-{ticket_id:04d}",
            "title": "Sample Ticket",
            "description": "This is a mock ticket for testing",
            "user_id": 1,
            "category": "software",
            "priority": "medium",
            "status": "open",
            "created_at": "2026-02-01T10:00:00",
            "updated_at": "2026-02-01T10:00:00"
        }
    
    def get_ticket_by_number(self, ticket_number: str) -> Optional[Dict]:
        """Get ticket by ticket number"""
        for ticket in self._tickets.values():
            if ticket["ticket_number"] == ticket_number:
                return ticket
        
        # Return sample ticket
        return {
            "id": 1,
            "ticket_number": ticket_number,
            "title": "Sample Ticket",
            "description": "This is a mock ticket for testing",
            "category": "hardware",
            "priority": "high",
            "status": "in_progress",
            "created_at": "2026-02-01T10:00:00",
            "updated_at": "2026-02-01T12:30:00"
        }
    
    def get_user_tickets(self, slack_user_id: str) -> List[Dict]:
        """Get all tickets for a user"""
        # Return all mock tickets
        if self._tickets:
            return list(self._tickets.values())
        
        # Return sample tickets
        return [
            {
                "id": 1,
                "ticket_number": "TKT-2026-0001",
                "title": "Laptop not starting",
                "description": "My laptop won't turn on",
                "category": "hardware",
                "priority": "high",
                "status": "in_progress",
                "created_at": "2026-02-01T09:00:00",
                "updated_at": "2026-02-01T09:30:00"
            },
            {
                "id": 2,
                "ticket_number": "TKT-2026-0002",
                "title": "Email not working",
                "description": "Can't send emails",
                "category": "email",
                "priority": "medium",
                "status": "open",
                "created_at": "2026-02-01T10:15:00",
                "updated_at": "2026-02-01T10:15:00"
            }
        ]
    
    def search_kb(self, query: str) -> List[Dict]:
        """Search mock knowledge base"""
        # Return sample KB articles
        articles = [
            {
                "id": 1,
                "title": "How to Set Up Printer",
                "question": "How do I set up my printer?",
                "answer": "To set up your printer:\n1. Connect to network\n2. Install drivers\n3. Add printer in Settings\n4. Test print page",
                "category": "printer",
                "view_count": 45,
                "helpful_count": 32,
                "is_active": True
            },
            {
                "id": 2,
                "title": "Reset Password",
                "question": "How do I reset my password?",
                "answer": "To reset your password:\n1. Go to password.company.com\n2. Click 'Forgot Password'\n3. Enter your email\n4. Check your email for reset link",
                "category": "account",
                "view_count": 128,
                "helpful_count": 95,
                "is_active": True
            },
            {
                "id": 3,
                "title": "VPN Connection Issues",
                "question": "Why can't I connect to VPN?",
                "answer": "Common VPN solutions:\n1. Check internet connection\n2. Verify credentials\n3. Restart VPN client\n4. Contact IT if issue persists",
                "category": "network",
                "view_count": 76,
                "helpful_count": 54,
                "is_active": True
            }
        ]
        
        # Filter by query
        query_lower = query.lower()
        filtered = [a for a in articles if query_lower in a["title"].lower() or 
                    query_lower in a["answer"].lower() or
                    query_lower in a["category"].lower()]
        
        return filtered if filtered else articles[:2]
    
    def update_ticket_status(self, ticket_id: int, status: str) -> Dict:
        """Update mock ticket status"""
        if ticket_id in self._tickets:
            self._tickets[ticket_id]["status"] = status
            self._tickets[ticket_id]["updated_at"] = datetime.now().isoformat()
            return self._tickets[ticket_id]
        
        return {
            "id": ticket_id,
            "ticket_number": f"TKT-2026-{ticket_id:04d}",
            "status": status,
            "message": "Ticket updated successfully"
        }
