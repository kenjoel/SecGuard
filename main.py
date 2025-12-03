import argparse
import sys
from secguard.agents.orchestrator import AssessmentOrchestratorAgent

def main():
    parser = argparse.ArgumentParser(description="SecGuard: AI Security & Compliance Copilot")
    parser.add_argument("--scope", type=str, required=True, help="Target environment scope (e.g. prod, dev, service-name)")
    parser.add_argument("--runbook", type=str, required=True, help="Path to the Runbook definition file")
    
    args = parser.parse_args()
    
    try:
        orchestrator = AssessmentOrchestratorAgent()
        orchestrator.run_assessment(scope=args.scope, runbook_path=args.runbook)
    except Exception as e:
        print(f"\n[CRITICAL ERROR] The assessment failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
