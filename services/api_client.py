"""
API Client for Fixora Backend
Handles all HTTP requests to the FastAPI backend
"""

import requests
import logging
import os
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class FixoraAPIClient:
    """Client for interacting with Fixora Backend API"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        headers = {
            'Content-Type': 'application/json'
        }
        internal_token = os.environ.get("BACKEND_INTERNAL_TOKEN")
        internal_user_id = os.environ.get("BACKEND_INTERNAL_USER_ID")
        internal_org_id = os.environ.get("BACKEND_INTERNAL_ORG_ID")
        if internal_token:
            headers["X-Internal-Token"] = internal_token
            if internal_user_id:
                headers["X-Internal-User-Id"] = internal_user_id
            if internal_org_id:
                headers["X-Internal-Org-Id"] = internal_org_id
        backend_token = os.environ.get("BACKEND_AUTH_TOKEN") or os.environ.get("API_AUTH_TOKEN")
        if backend_token:
            headers['Authorization'] = f'Bearer {backend_token}'
        self.session.headers.update(headers)
        self.admin_email = os.environ.get("BACKEND_ADMIN_EMAIL")
        self.admin_password = os.environ.get("BACKEND_ADMIN_PASSWORD")

    def _login(self) -> bool:
        if not self.admin_email or not self.admin_password:
            return False
        try:
            response = requests.post(
                f"{self.base_url}/auth/login",
                data={
                    "username": self.admin_email,
                    "password": self.admin_password,
                },
                timeout=15,
            )
            if response.status_code != 200:
                logger.error(
                    "Backend login failed: %s %s",
                    response.status_code,
                    response.text,
                )
                return False
            token = response.json().get("access_token")
            if not token:
                return False
            self.session.headers["Authorization"] = f"Bearer {token}"
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error logging in to backend: {e}")
            return False

    def _request(self, method: str, url: str, **kwargs) -> requests.Response:
        if not self.session.headers.get("Authorization"):
            self._login()
        response = self.session.request(method, url, **kwargs)
        if response.status_code == 401 and self._login():
            response = self.session.request(method, url, **kwargs)
        return response
    
    def create_ticket(self, user_id: str, title: str, description: str) -> Dict:
        """Create a new support ticket"""
        try:
            # First, get or create user by Slack ID
            user = self._get_or_create_user(user_id)
            
            payload = {
                "title": title,
                "description": description,
                "category": "other",  # AI will auto-classify via n8n
                "user_id": user["id"]
            }
            
            response = self._request(
                "POST",
                f"{self.base_url}/tickets/",
                json=payload
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating ticket: {e}")
            raise
    
    def get_ticket(self, ticket_id: int) -> Dict:
        """Get ticket details by ID"""
        try:
            response = self._request("GET", f"{self.base_url}/tickets/{ticket_id}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching ticket: {e}")
            raise
    
    def get_ticket_by_number(self, ticket_number: str) -> Optional[Dict]:
        """Get ticket by ticket number (TKT-2026-0001)"""
        try:
            response = self._request(
                "GET",
                f"{self.base_url}/tickets/number/{ticket_number}"
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching ticket by number: {e}")
            return None
    
    def get_user_tickets(self, slack_user_id: str) -> List[Dict]:
        """Get all tickets for a user"""
        try:
            user = self._get_user_by_slack_id(slack_user_id)
            if not user:
                return []

            response = self._request(
                "GET",
                f"{self.base_url}/tickets/",
                params={"user_id": user["id"], "page": 1, "page_size": 20}
            )
            response.raise_for_status()
            data = response.json()
            # Backend returns paginated response: {tickets: [], total: x, page: y, page_size: z}
            return data.get('tickets', []) if isinstance(data, dict) else data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching user tickets: {e}")
            return []
    
    def search_kb(self, query: str) -> List[Dict]:
        """Search knowledge base"""
        try:
            response = self._request(
                "GET",
                f"{self.base_url}/kb/search",
                params={"q": query}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching KB: {e}")
            return []
    
    def update_ticket_status(self, ticket_id: int, status: str) -> Dict:
        """Update ticket status"""
        try:
            response = self._request(
                "PATCH",
                f"{self.base_url}/tickets/{ticket_id}/status",
                json={"status": status}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error updating ticket status: {e}")
            raise
    
    def _get_user_by_slack_id(self, slack_user_id: str) -> Optional[Dict]:
        """Get user by Slack ID"""
        try:
            response = self._request(
                "GET",
                f"{self.base_url}/users/slack/{slack_user_id}"
            )
            if response.status_code == 200:
                return response.json()
            return None
        except requests.exceptions.RequestException:
            return None
    
    def _get_or_create_user(self, slack_user_id: str) -> Dict:
        """Get existing user or create new one"""
        user = self._get_user_by_slack_id(slack_user_id)
        if user:
            return user
        
        # Create new user with all required fields
        try:
            payload = {
                "email": f"{slack_user_id}@fixora.com",  # Use valid domain
                "full_name": "Slack User",
                "teams_user_id": slack_user_id,
                "department": "General",  # Added required field
                "role": "employee"
            }
            response = self._request(
                "POST",
                f"{self.base_url}/users/",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating user: {e}")
            logger.error(f"Response: {response.text if 'response' in locals() else 'No response'}")
            raise
