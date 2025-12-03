import json
import os
from typing import Dict, Any, List
from datetime import datetime

class HistoryStore:
    """
    Manages long-term history of assessment runs. 
    Persists summaries to a local JSON file.
    """
    
    def __init__(self, storage_path="secguard_history.json"):
        self.storage_path = storage_path
        self._ensure_storage()

    def _ensure_storage(self):
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, "w") as f:
                json.dump([], f)

    def save_run_summary(self, 
                         scope: str, 
                         runbook: str, 
                         timestamp: str, 
                         total_controls: int, 
                         pass_rate: float,
                         incident_count: int):
        
        entry = {
            "scope": scope,
            "runbook": runbook,
            "timestamp": timestamp,
            "total_controls": total_controls,
            "pass_rate": pass_rate,
            "incident_count": incident_count
        }

        with open(self.storage_path, "r") as f:
            history = json.load(f)
        
        history.append(entry)
        
        with open(self.storage_path, "w") as f:
            json.dump(history, f, indent=2)

    def get_history(self, scope: str, runbook: str) -> List[Dict[str, Any]]:
        with open(self.storage_path, "r") as f:
            history = json.load(f)
        
        # Filter for relevant history
        return [
            h for h in history 
            if h["scope"] == scope and h["runbook"] == runbook
        ]
