from typing import Optional, List
from secguard.models import AssessmentState, TestPlan, TestResult, NormalizedFinding, Incident, Ticket

class InMemorySessionService:
    """
    Manages the state of the current assessment run using InMemory Storage.
    In a real system, this might be Redis or a Database.
    """
    
    def __init__(self):
        self.current_state: Optional[AssessmentState] = None

    def create_session(self, target_scope: str, runbook_path: str) -> AssessmentState:
        self.current_state = AssessmentState(
            target_scope=target_scope,
            runbook_path=runbook_path
        )
        return self.current_state

    def get_state(self) -> AssessmentState:
        if not self.current_state:
            raise ValueError("No active session.")
        return self.current_state

    def update_plan(self, plan: TestPlan):
        self.get_state().plan = plan

    def add_test_results(self, results: List[TestResult]):
        self.get_state().test_results.extend(results)

    def add_findings(self, findings: List[NormalizedFinding]):
        self.get_state().findings.extend(findings)

    def add_incidents(self, incidents: List[Incident]):
        self.get_state().incidents.extend(incidents)

    def add_tickets(self, tickets: List[Ticket]):
        self.get_state().tickets.extend(tickets)

    def set_final_report(self, report: str):
        self.get_state().final_report = report
