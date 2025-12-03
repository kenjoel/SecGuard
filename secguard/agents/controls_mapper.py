from typing import List
from secguard.models import NormalizedFinding
from secguard.tools.controls_catalog import ControlsCatalogTool

class ControlsMapperAgent:
    """
    Enriches findings with GRC control information.
    """
    
    def __init__(self):
        self.catalog = ControlsCatalogTool()

    def map_controls(self, findings: List[NormalizedFinding]) -> List[NormalizedFinding]:
        print(f"[ControlsMapper] Mapping controls for {len(findings)} findings...")
        
        for finding in findings:
            control_info = self.catalog.lookup_control(finding.control_id)
            
            finding.control_family = control_info.get("family")
            finding.control_description = control_info.get("description")
            # We append the family into the description for visibility
            finding.description = f"[{control_info.get('family')}] " + finding.description
            
        return findings
