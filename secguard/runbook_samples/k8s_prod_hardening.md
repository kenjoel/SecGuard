# Kubernetes Production Hardening Runbook

This runbook defines the security controls for production Kubernetes clusters.

## Scope: Production

## Controls

### Control: No Critical Vulnerabilities
- ID: SEC-001
- Tool: run_container_scan
- Parameters: 
  - image_id: "vulnerable-app:latest" (simulated target)
- Expect: status == "CLEAN"

### Control: Storage Encryption
- ID: SEC-002
- Tool: check_bucket_encryption
- Parameters:
  - bucket_name: "prod-data-bucket"
- Expect: compliant == True

### Control: No Public Protocols
- ID: SEC-003
- Tool: list_public_endpoints
- Parameters:
  - service_name: "prod-frontend"
- Expect: exposed == False
