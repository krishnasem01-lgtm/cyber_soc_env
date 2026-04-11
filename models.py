import time
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from openenv.core.env_server.types import Observation


# --- Enums ---

class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class NodeStatus(str, Enum):
    CLEAN = "clean"
    SUSPICIOUS = "suspicious"
    INFECTED = "infected"
    ISOLATED = "isolated"
    PATCHED = "patched"

class AlertType(str, Enum):
    MALWARE = "malware_detected"
    LATERAL = "lateral_movement"
    EXFIL = "data_exfiltration"
    PRIVESC = "privilege_escalation"
    RECON = "reconnaissance"
    BRUTEFORCE = "brute_force"
    C2 = "c2_communication"
    RANSOMWARE = "ransomware_activity"


# --- Models ---

class NetworkNode(BaseModel):
    node_id: str
    hostname: str
    ip: str
    role: str
    os: str
    status: NodeStatus = NodeStatus.CLEAN
    open_ports: List[int] = Field(default_factory=list)
    running_processes: List[str] = Field(default_factory=list)
    connections: List[str] = Field(default_factory=list)
    vulnerabilities: List[str] = Field(default_factory=list)
    last_seen: float = Field(default_factory=time.time)

class Alert(BaseModel):
    alert_id: str
    alert_type: AlertType
    severity: Severity
    source_node: str
    target_node: Optional[str] = None
    timestamp: float = Field(default_factory=time.time)
    description: str
    ioc: List[str] = Field(default_factory=list)
    acknowledged: bool = False

class CyberSocObservation(Observation):
    step: int
    alerts: List[Alert]
    network_nodes: List[NetworkNode]
    active_connections: List[Dict[str, str]]
    threat_intel: List[str]
    available_actions: List[str]
    incident_summary: str
    time_elapsed: float
    containment_score: float         # 0.0–1.0 running metric
    spread_risk: float               # 0.0–1.0 how fast threat is spreading
    task_level: int = 1
    task_score: float = 0.0
    reward: float = 0.0
    done: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)

class CyberSocAction(BaseModel):
    action_type: str
    target: str
    params: Dict[str, Any] = Field(default_factory=dict)
