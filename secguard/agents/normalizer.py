import json
from typing import List
from secguard.models import TestResult, NormalizedFinding, Severity, Status
from secguard.tools.asset_inventory import AssetInventoryTool

class FindingsNormalizerAgent:
    """
    Normalizes raw test results into structured Findings and enriches them with Asset metadata.
    """
    
    def __init__(self):
        self.asset_tool = AssetInventoryTool()

    def normalize_results(self, results: List[TestResult], env: str) -> List[NormalizedFinding]:
        findings = []
        print(f"[Normalizer] Processing {len(results)} results...")
        
        for res in results:
            if res.status == Status.PASS:
                continue # We only generate findings for failures/errors
            
            # Simple heuristic to determine asset name from raw data
            # Real agent would use intelligent parsing
            raw_data = res.raw_output.get("data", {})
            asset_name = "unknown"
            
            if isinstance(raw_data, dict):
                 asset_name = raw_data.get("image") or raw_data.get("resource") or "unknown"
            elif isinstance(raw_data, list) and len(raw_data) > 0:
                 # assume the first item might hint, or we use the parameters from the check if we had access to plan here.
                 # For simplicity in this demo, we'll dummy it if missing.
                 asset_name = "production-service" 

            # Enrich with Asset Inventory
            asset_meta = self.asset_tool.get_asset_metadata(asset_name)
            
            # Determine Severity (Default High if critical keyword found)
            severity = Severity.MEDIUM
            desc = str(raw_data)
            if "CRITICAL" in desc or "HIGH" in desc:
                severity = Severity.HIGH
            if "LOW" in desc:
                severity = Severity.LOW

            finding = NormalizedFinding(
                control_id=res.control_id,
                severity=severity,
                asset_id=asset_name,
                asset_type="Unknown", # Could infer from tool name
                environment=env,
                service_owner=asset_meta.get("owner"),
                description=f"Control {res.control_id} Failed. Output: {desc[:200]}...",
                raw_evidence_ref=res.check_id
            )
            findings.append(finding)
            
        print(f"[Normalizer] Generated {len(findings)} normalized findings.")
        return findings
