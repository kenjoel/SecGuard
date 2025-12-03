import random
from typing import Dict, Any

class TicketingTool:
    """
    Simulated Ticketing System (e.g. Jira, Linear).
    """

    def create_ticket(self, payload: Dict[str, Any]) -> Dict[str, str]:
        """
        Creates a ticket in the issue tracker.
        """
        ticket_id = f"TICKET-{random.randint(5000, 9999)}"
        # In a real app, this would POST to an API
        print(f"[TicketingTool] Creating ticket for '{payload.get('title')}' assigned to {payload.get('assignee')}")
        
        return {
            "id": ticket_id,
            "url": f"https://tracker.example.com/browse/{ticket_id}"
        }
