import re
import json
import os
from typing import List
from dotenv import load_dotenv
from secguard.models import TestPlan, ControlCheck

# Attempt to import Google AI
try:
    import google.generativeai as genai
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False

load_dotenv()

class RunbookPlannerAgent:
    """
    Parses a runbook file and generates a Test Plan.
    Uses Google Gemini API if available, otherwise falls back to regex.
    """
    
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        self.use_ai = AI_AVAILABLE and api_key
        
        if self.use_ai:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-pro')
            except Exception as e:
                print(f"[RunbookPlanner] Warning: AI init failed ({e}). Using fallback logic.")
                self.use_ai = False

    def plan_assessment(self, runbook_path: str, target_scope: str) -> TestPlan:
        print(f"[RunbookPlanner] Reading {runbook_path} for scope '{target_scope}'...")
        
        with open(runbook_path, "r") as f:
            content = f.read()

        if self.use_ai:
            checks = self._plan_with_ai(content, target_scope)
        else:
            checks = self._plan_with_regex(content)
        
        plan = TestPlan(
            runbook_name=runbook_path,
            checks=checks
        )
        
        print(f"[RunbookPlanner] Generated plan with {len(checks)} checks.")
        return plan

    def _plan_with_ai(self, content: str, scope: str) -> List[ControlCheck]:
        print("[RunbookPlanner] Querying Gemini Pro to interpret runbook...")
        
        prompt = f"""
        Read the following runbook and extract a list of Control Checks for the scope '{scope}'.
        
        Return the result ONLY as a RAW JSON list of objects. Do not use Markdown code blocks. 
        Each object must have: 
        - "control_id" (string)
        - "description" (string)
        - "tool_name" (string, e.g. run_container_scan, check_bucket_encryption, list_public_endpoints)
        - "parameters" (dictionary of key-value pairs needed for the tool)
        - "expected_condition" (string)
        
        RUNBOOK CONTENT:
        {content}
        """
        
        try:
            response = self.model.generate_content(prompt)
            data = response.text
            # Clean up potential markdown formatting from LLM
            data = data.replace("```json", "").replace("```", "").strip()
            
            checks_data = json.loads(data)
            checks = []
            for item in checks_data:
                checks.append(ControlCheck(**item))
            return checks
            
        except Exception as e:
            print(f"[RunbookPlanner] AI Generation failed: {e}. Falling back to regex.")
            return self._plan_with_regex(content)

    def _plan_with_regex(self, content: str) -> List[ControlCheck]:
        print("[RunbookPlanner] Using internal parsing logic (Regex)...")
        checks = []
        controls = content.split("### Control:")
        for section in controls[1:]: # Skip preamble
            lines = section.strip().split('\n')
            
            # Extract ID
            id_match = re.search(r"- ID:\s*(.+)", section)
            control_id = id_match.group(1).strip() if id_match else "UNKNOWN"
            
            # Extract Tool
            tool_match = re.search(r"- Tool:\s*(.+)", section)
            tool_name = tool_match.group(1).strip() if tool_match else "unknown_tool"
            
            # Extract Expectation
            expect_match = re.search(r"- Expect:\s*(.+)", section)
            expected = expect_match.group(1).strip() if expect_match else "True"
            
            # Extract Parameters (Simplified)
            params = {}
            if "Parameters:" in section:
                try:
                    param_block = section.split("Parameters:")[1].split("- Expect:")[0]
                    for line in param_block.split('\n'):
                        if ":" in line:
                            key, val = line.split(":", 1)
                            clean_val = val.strip().strip('"').split('"')[0].strip()
                            params[key.strip().replace("- ", "")] = clean_val
                except IndexError:
                    pass

            check = ControlCheck(
                control_id=control_id,
                description=lines[0].strip(),
                tool_name=tool_name,
                parameters=params,
                expected_condition=expected
            )
            checks.append(check)
            
        return checks
