from typing import Dict, Optional

class AssetInventoryTool:
    """
    Simulated Asset Inventory/CMDB.
    """
    
    def __init__(self):
        # Mock database
        self.assets = {
            "prod-payment-service": {
                "owner": "payments-team@example.com",
                "criticality": "CRITICAL",
                "data_classification": "PCI-DSS",
                "environment": "prod"
            },
            "dev-payment-service": {
                "owner": "payments-team@example.com",
                "criticality": "LOW",
                "data_classification": "Internal",
                "environment": "dev"
            },
            "prod-frontend": {
                "owner": "web-team@example.com",
                "criticality": "HIGH",
                "data_classification": "PII",
                "environment": "prod"
            },
            "marketing-site": {
                "owner": "marketing-tech@example.com",
                "criticality": "MEDIUM",
                "data_classification": "Public",
                "environment": "prod"
            }
        }

    def get_asset_metadata(self, asset_name: str) -> Dict[str, str]:
        """
        Retrieves metadata for a given asset. Returns defaults if not found.
        """
        # Simple fuzzy matching for demo purposes
        for key, value in self.assets.items():
            if key in asset_name or asset_name in key:
                return value
        
        return {
            "owner": "unknown",
            "criticality": "UNKNOWN",
            "data_classification": "Unknown",
            "environment": "unknown"
        }
