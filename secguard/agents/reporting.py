from datetime import datetime
from secguard.models import AssessmentState, Status
from secguard.memory.history_store import HistoryStore
from secguard.tools.report_export import ReportExporterTool

class ReportingAgent:
    """
    Generates human-readable compliance reports.
    """
    def __init__(self):
        self.history_store = HistoryStore()
        self.exporter = ReportExporterTool()

    def generate_report(self, state: AssessmentState) -> str:
        print("[ReportingAgent] structured report generation started...")
        
        # Calculate Stats
        total_tests = len(state.test_results)
        passed_tests = sum(1 for r in state.test_results if r.status == Status.PASS)
        fail_tests = sum(1 for r in state.test_results if r.status == Status.FAIL)
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Save to History
        timestamp_str = datetime.now().isoformat()
        self.history_store.save_run_summary(
            scope=state.target_scope,
            runbook=state.runbook_path,
            timestamp=timestamp_str,
            total_controls=total_tests,
            pass_rate=pass_rate,
            incident_count=len(state.incidents)
        )
        
        # Get comparison history
        history = self.history_store.get_history(state.target_scope, state.runbook_path)
        prev_run = history[-2] if len(history) > 1 else None

        # Build Markdown
        md = f"# SecGuard Assessment Report\n\n"
        md += f"**Scope:** {state.target_scope}\n"
        md += f"**Runbook:** {state.runbook_path}\n"
        md += f"**Date:** {timestamp_str}\n\n"
        
        md += "## Executive Summary\n"
        md += f"- **Compliance Score:** {pass_rate:.1f}%\n"
        md += f"- **Tests Executed:** {total_tests}\n"
        md += f"- **Failures:** {fail_tests}\n"
        md += f"- **Open Incidents:** {len(state.incidents)}\n"
        
        if prev_run:
             md += f"\n*Trend: Previous run had {prev_run['pass_rate']:.1f}% compliance with {prev_run['incident_count']} incidents.*\n"

        md += "\n## Incidents & Action Items\n"
        if not state.incidents:
            md += "No incidents found. Good job!\n"
        
        for inc in state.incidents:
            md += f"### [{inc.priority}] {inc.title}\n"
            md += f"{inc.rationale}\n\n"
            md += f"**Ticket:** [{inc.remediation_ticket_id}]({state.tickets[0].url if state.tickets else '#'}) \n\n"
            
        md += "\n## Detailed Test Results\n"
        md += "| Control | Tool | Status | Message |\n"
        md += "| --- | --- | --- | --- |\n"
        for res in state.test_results:
            icon = "✅" if res.status == Status.PASS else "❌"
            md += f"| {res.control_id} | {res.tool_name} | {icon} {res.status.value} | {res.message or ''} |\n"

        # Export
        filename = f"secguard_report_{state.target_scope}_{int(datetime.now().timestamp())}.md"
        local_path = self.exporter.write_report(md, filename)
        print(f"[ReportingAgent] {local_path}")
        
        return md
