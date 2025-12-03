from typing import List
from secguard.models import Incident, Ticket, TicketPayload
from secguard.tools.ticketing import TicketingTool

class RemediationWriterAgent:
    """
    Drafts remediation tickets for incidents.
    """
    
    def __init__(self):
        self.ticketing_tool = TicketingTool()

    def create_tickets(self, incidents: List[Incident]) -> List[Ticket]:
        tickets = []
        print(f"[RemediationWriter] Drafting tickets for {len(incidents)} incidents...")
        
        for incident in incidents:
            # Construct Payload
            description = (
                f"## Incident: {incident.title}\n\n"
                f"**Rationale:** {incident.rationale}\n\n"
                f"### Affected Assets:\n"
            )
            
            for f in incident.findings:
                description += f"- {f.asset_id} (Env: {f.environment})\n"
                description += f"  - Detail: {f.description}\n"
            
            description += "\n### Recommended Action:\n"
            description += "Please investigate the specific control failures and apply the necessary patches or configuration changes."
            
            # Simple heuristic for assignee
            assignee = incident.findings[0].service_owner if incident.findings else "security-team@example.com"
            
            payload = TicketPayload(
                title=f"[SecGuard] {incident.title}",
                description=description,
                priority=incident.priority,
                assignee=assignee,
                tags=["security", "automated-finding"]
            )
            
            # Call tool
            response = self.ticketing_tool.create_ticket(payload.model_dump())
            
            ticket = Ticket(
                id=response["id"],
                payload=payload,
                url=response["url"]
            )
            incident.remediation_ticket_id = ticket.id
            tickets.append(ticket)
            
        print(f"[RemediationWriter] Created {len(tickets)} tickets.")
        return tickets
