from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
import uuid

# --- Core Enums ---

class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"

class Status(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"

# --- Planning Models ---

class ControlCheck(BaseModel):
    control_id: str
    description: str
    tool_name: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    expected_condition: str

class TestPlan(BaseModel):
    runbook_name: str
    checks: List[ControlCheck]

# --- Execution Models ---

class TestResult(BaseModel):
    check_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    control_id: str
    tool_name: str
    status: Status
    raw_output: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)
    message: Optional[str] = None

# --- Normalization Models ---

class NormalizedFinding(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    control_id: str
    control_family: Optional[str] = None
    control_description: Optional[str] = None
    severity: Severity
    asset_id: str
    asset_type: str
    environment: str
    service_owner: Optional[str] = None
    description: str
    remediation_suggestion: Optional[str] = None
    raw_evidence_ref: str  # Reference to TestResult ID
    timestamp: datetime = Field(default_factory=datetime.now)

# --- Triage Models ---

class IncidentPriority(str, Enum):
    P0 = "P0" # Immediate
    P1 = "P1" # Urgent
    P2 = "P2" # Next Sprint
    P3 = "P3" # Backlog

class Incident(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    priority: IncidentPriority
    rationale: str
    findings: List[NormalizedFinding]
    status: str = "OPEN"
    remediation_ticket_id: Optional[str] = None

# --- Remediation Models ---

class TicketPayload(BaseModel):
    title: str
    description: str
    priority: str
    assignee: str
    tags: List[str]

class Ticket(BaseModel):
    id: str
    payload: TicketPayload
    url: str # mock url

# --- State/Session Models ---

class AssessmentState(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    target_scope: str # e.g. "prod-cluster-1"
    runbook_path: str
    start_time: datetime = Field(default_factory=datetime.now)
    
    plan: Optional[TestPlan] = None
    test_results: List[TestResult] = Field(default_factory=list)
    findings: List[NormalizedFinding] = Field(default_factory=list)
    incidents: List[Incident] = Field(default_factory=list)
    tickets: List[Ticket] = Field(default_factory=list)
    final_report: Optional[str] = None
