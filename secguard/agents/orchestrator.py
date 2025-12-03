from secguard.memory.session_service import InMemorySessionService
from secguard.agents.runbook_planner import RunbookPlannerAgent
from secguard.agents.test_execution import TestExecutionAgent
from secguard.agents.normalizer import FindingsNormalizerAgent
from secguard.agents.controls_mapper import ControlsMapperAgent
from secguard.agents.triage import TriageAgent
from secguard.agents.remediation import RemediationWriterAgent
from secguard.agents.reporting import ReportingAgent

class AssessmentOrchestratorAgent:
    """
    Orchestrates the end-to-end security assessment lifecycle.
    """
    
    def __init__(self):
        # Initialize Services & Agents
        self.session_service = InMemorySessionService()
        
        self.runbook_planner = RunbookPlannerAgent()
        self.test_execution = TestExecutionAgent()
        self.normalizer = FindingsNormalizerAgent()
        self.controls_mapper = ControlsMapperAgent()
        self.triage = TriageAgent()
        self.remediation = RemediationWriterAgent()
        self.reporting = ReportingAgent()

    def run_assessment(self, scope: str, runbook_path: str):
        print(f"=== Starting SecGuard Assessment for {scope} ===")
        
        # 1. Initialize Session
        self.session_service.create_session(scope, runbook_path)
        
        # 2. Plan
        plan = self.runbook_planner.plan_assessment(runbook_path, scope)
        self.session_service.update_plan(plan)
        
        # 3. Execute
        results = self.test_execution.execute_plan(plan)
        self.session_service.add_test_results(results)
        
        # 4. Normalize
        findings = self.normalizer.normalize_results(results, scope)
        self.session_service.add_findings(findings)
        
        if not findings:
            print("No findings detected. Skipping Triage & Remediation.")
        else:
            # 5. Map Controls
            mapped_findings = self.controls_mapper.map_controls(findings)
            # (In place update effectively, but explicit calls help clarity)

            # 6. Triage
            incidents = self.triage.triage_findings(mapped_findings)
            self.session_service.add_incidents(incidents)
            
            # 7. Remediate
            tickets = self.remediation.create_tickets(incidents)
            self.session_service.add_tickets(tickets)
            
        # 8. Report
        final_report = self.reporting.generate_report(self.session_service.get_state())
        self.session_service.set_final_report(final_report)
        
        print("=== Assessment Completed Successfully ===")
        return self.session_service.get_state()
