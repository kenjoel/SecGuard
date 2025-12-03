from typing import List, Any
from secguard.models import TestPlan, TestResult, Status
from secguard.tools.scanners import CloudScannerTool

class TestExecutionAgent:
    """
    Executes the Test Plan using configured tools.
    """
    
    def __init__(self):
        # We initialize the tools here (or inject them)
        self.scanner_tool = CloudScannerTool()

    def execute_plan(self, plan: TestPlan) -> List[TestResult]:
        results = []
        print(f"[TestExecution] Starting execution of {len(plan.checks)} checks...")
        
        for check in plan.checks:
            print(f"  > Running check {check.control_id}: {check.description} using {check.tool_name}")
            
            # Dynamic Dispatch for tools
            result_data = {}
            status = Status.ERROR
            msg = None
            
            try:
                if check.tool_name == "run_container_scan":
                    result_data = self.scanner_tool.run_container_scan(**check.parameters)
                elif check.tool_name == "check_bucket_encryption":
                    result_data = self.scanner_tool.check_bucket_encryption(**check.parameters)
                elif check.tool_name == "list_public_endpoints":
                    result_data = self.scanner_tool.list_public_endpoints(**check.parameters)
                else:
                    msg = f"Tool {check.tool_name} not found."
                
                # Simple evaluation logic (in reality, Agent would eval this)
                status = self._evaluate_condition(result_data, check.expected_condition)
                
            except Exception as e:
                msg = str(e)
                status = Status.ERROR
            
            result = TestResult(
                control_id=check.control_id,
                tool_name=check.tool_name,
                status=status,
                raw_output={"data": result_data} if isinstance(result_data, (dict, list)) else {"data": str(result_data)},
                message=msg
            )
            results.append(result)
            
        print(f"[TestExecution] Completed. Pass: {sum(1 for r in results if r.status == Status.PASS)}/{len(results)}")
        return results

    def _evaluate_condition(self, data: Any, condition: str) -> Status:
        # Very simple expression evaluator for the demo
        # Supports: status == "VALUE", compliant == True, exposed == False
        
        try:
            # Flatten data for easier check
            # For list_public_endpoints, data is a list.
            if isinstance(data, list):
                if "exposed == False" in condition:
                    # Fail if any item is exposed
                    any_exposed = any(item.get("exposed", False) for item in data)
                    return Status.FAIL if any_exposed else Status.PASS
                    
            if isinstance(data, dict):
                # Check 1: status == "CLEAN"
                if 'status == "CLEAN"' in condition:
                    return Status.PASS if data.get("status") == "CLEAN" else Status.FAIL
                
                # Check 2: compliant == True
                if 'compliant == True' in condition:
                     return Status.PASS if data.get("compliant") is True else Status.FAIL

            return Status.PASS # default fallback for demo
        except:
            return Status.ERROR
