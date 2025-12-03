import random
from typing import Dict, Any, List

class CloudScannerTool:
    """
    Simulated cloud security scanner.
    """

    def run_container_scan(self, image_id: str) -> Dict[str, Any]:
        """
        Simulates scanning a container image for vulnerabilities.
        """
        # Deterministic simulation based on image_id content
        if "vulnerable" in image_id:
            return {
                "scan_id": f"scan-{random.randint(1000,9999)}",
                "image": image_id,
                "vulnerabilities": [
                    {"cve": "CVE-2023-1234", "severity": "HIGH", "package": "openssl"},
                    {"cve": "CVE-2023-5678", "severity": "MEDIUM", "package": "libxml2"}
                ],
                "status": "VULNERABILITIES_FOUND"
            }
        elif "secure" in image_id:
             return {
                "scan_id": f"scan-{random.randint(1000,9999)}",
                "image": image_id,
                "vulnerabilities": [],
                "status": "CLEAN"
            }
        else:
             # Random behavior for generic names
             if random.random() < 0.3:
                 return {
                    "scan_id": f"scan-{random.randint(1000,9999)}",
                    "image": image_id,
                    "vulnerabilities": [
                        {"cve": "CVE-2024-0001", "severity": "LOW", "package": "curl"}
                    ],
                    "status": "VULNERABILITIES_FOUND"
                }
             return {
                "scan_id": f"scan-{random.randint(1000,9999)}",
                "image": image_id,
                "vulnerabilities": [],
                "status": "CLEAN"
            }

    def check_bucket_encryption(self, bucket_name: str) -> Dict[str, Any]:
        """
        Simulates checking if a storage bucket is encrypted.
        """
        if "public" in bucket_name or "insecure" in bucket_name:
             return {
                "resource": bucket_name,
                "encrypted": False,
                "encryption_type": "NONE",
                "compliant": False
            }
        
        return {
            "resource": bucket_name,
            "encrypted": True,
            "encryption_type": "AWS_KMS",
            "compliant": True
        }

    def list_public_endpoints(self, service_name: str) -> List[Dict[str, Any]]:
        """
        Simulates listing public endpoints for a service.
        """
        if "frontend" in service_name:
             return [
                 {"url": "https://api.example.com", "exposed": True, "auth_required": True},
                 {"url": "http://api.example.com", "exposed": True, "auth_required": False} # HTTP is bad
             ]
        
        # Backend usually shouldn't be exposed
        if "backend" in service_name or "db" in service_name:
             return [] # No public endpoints

        return []
