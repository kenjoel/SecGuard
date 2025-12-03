from typing import Dict, Any, Optional

class ControlsCatalogTool:
    """
    Simulated Governance, Risk, and Compliance (GRC) Controls Catalog.
    """
    
    def __init__(self):
        self.controls = {
            "SEC-001": {
                "family": "Container Security",
                "name": "No Critical Vulnerabilities",
                "description": "Container images must not contain any critical CVEs.",
                "frameworks": ["SOC2", "ISO27001"]
            },
            "SEC-002": {
                "family": "Data Protection",
                "name": "Storage Encryption",
                "description": "All object storage buckets must be encrypted at rest.",
                "frameworks": ["SOC2", "HIPAA"]
            },
            "SEC-003": {
                "family": "Network Security",
                "name": "No Public Protocols",
                "description": "Services must not expose HTTP or Telnet directly to the internet.",
                "frameworks": ["PCI-DSS"]
            }
        }

    def lookup_control(self, control_id: str) -> Dict[str, Any]:
        """
        Retrieves detailed information about a control.
        """
        return self.controls.get(control_id, {
            "family": "Unknown",
            "name": "Unknown Control",
            "description": "Control details not found in catalog.",
            "frameworks": []
        })
