import os
import json
from typing import List, Dict
from collections import defaultdict
from secguard.models import NormalizedFinding, Incident, IncidentPriority, Severity

# Attempt to import Vertex AI
try:
    import vertexai
    from vertexai.generative_models import GenerativeModel
    VERTEX_AVAILABLE = True
except ImportError:
    VERTEX_AVAILABLE = False

class TriageAgent:
    """
    Groups findings into priority Incidents.
    Uses Vertex AI (Gemini) if available for intelligent grouping and prioritization.
    """
    
    def __init__(self):
        self.use_ai = VERTEX_AVAILABLE and os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if self.use_ai:
            try:
                # Initialize Vertex AI
                project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "secguard-demo")
                vertexai.init(project=project_id, location="us-central1")
                self.model = GenerativeModel("gemini-1.0-pro")
            except Exception as e:
                print(f"[TriageAgent] Warning: Vertex AI init failed ({e}). Using heuristics.")
                self.use_ai = False

    def triage_findings(self, findings: List[NormalizedFinding]) -> List[Incident]:
        print(f"[TriageAgent] Triaging {len(findings)} findings...")
        
        if self.use_ai:
            return self._triage_with_ai(findings)
        else:
            return self._triage_with_heuristics(findings)

    def _triage_with_ai(self, findings: List[NormalizedFinding]) -> List[Incident]:
        print("[TriageAgent] Querying Gemini to prioritize incidents...")
        
        # Prepare findings context
        findings_context = [f.model_dump_json() for f in findings]
        
        prompt = f"""
        You are a sophisticated Security Triage Agent.
        Review the following list of normalized security findings.
        Group related findings into Incidents.
        
        For each Incident, assign a Priority (P0, P1, P2, P3) based on severity and business impact.
        Provide a concise Rationale for the prioritization.
        
        FINDINGS:
        {json.dumps(findings_context)}
        
        Return the result ONLY as a JSON list of objects with keys: title, priority, rationale, and finding_ids (list of finding IDs belonging to this incident).
        """
        
        try:
            response = self.model.generate_content(prompt)
            data = response.text.replace("```json", "").replace("```", "").strip()
            incidents_data = json.loads(data)
            
            incidents = []
            findings_map = {f.id: f for f in findings}
            
            for item in incidents_data:
                related_findings = [findings_map[fid] for fid in item["finding_ids"] if fid in findings_map]
                if not related_findings:
                    continue
                    
                incidents.append(Incident(
                    title=item["title"],
                    priority=item["priority"],
                    rationale=item["rationale"],
                    findings=related_findings
                ))
            return incidents
            
        except Exception as e:
            print(f"[TriageAgent] AI Triage failed: {e}. Falling back to heuristics.")
            return self._triage_with_heuristics(findings)

    def _triage_with_heuristics(self, findings: List[NormalizedFinding]) -> List[Incident]:
        print("[TriageAgent] Using heuristic grouping...")
        
        # Group by Control + Asset Owner
        grouped: Dict[str, List[NormalizedFinding]] = defaultdict(list)
        
        for f in findings:
            key = f"{f.control_id}::{f.service_owner}"
            grouped[key].append(f)
            
        incidents = []
        for key, group in grouped.items():
            control_id, owner = key.split("::")
            
            max_severity = Severity.INFO
            for f in group:
                if f.severity == Severity.CRITICAL:
                    max_severity = Severity.CRITICAL
                    break
                if f.severity == Severity.HIGH:
                    max_severity = Severity.HIGH
                    
            priority = IncidentPriority.P3
            if max_severity == Severity.CRITICAL:
                priority = IncidentPriority.P0
            elif max_severity == Severity.HIGH:
                priority = IncidentPriority.P1
            elif max_severity == Severity.MEDIUM:
                priority = IncidentPriority.P2

            title = f"Security Gap: {group[0].control_description} ({len(group)} assets affected)"
            rationale = f"Detected {len(group)} failures for control {control_id}. Max severity: {max_severity}. Owner: {owner}."
            
            incidents.append(Incident(
                title=title,
                priority=priority,
                rationale=rationale,
                findings=group
            ))
            
        return incidents
