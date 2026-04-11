import copy
import random
import time
from uuid import uuid4
from typing import Any, Dict, List, Optional, Tuple

from openenv.core.env_server.interfaces import Environment
from openenv.core.env_server.types import State

try:
    from models import (
        Severity, NodeStatus, AlertType, NetworkNode, Alert, 
        CyberSocObservation, CyberSocAction
    )
except ImportError:
    from ..models import (
        Severity, NodeStatus, AlertType, NetworkNode, Alert, 
        CyberSocObservation, CyberSocAction
    )

# --- Valid IR Actions ---
VALID_ACTIONS = [
    "isolate_node", "restore_node", "block_ip", "unblock_ip", 
    "kill_process", "collect_forensics", "patch_vulnerability", 
    "reset_credentials", "acknowledge_alert", "escalate_alert", 
    "scan_node", "deploy_honeypot", "revoke_token", 
    "enable_mfa", "snapshot_node", "wipe_node"
]

def _make_node(nid, hostname, ip, role, os_, ports, procs, vulns=None):
    return NetworkNode(
        node_id=nid,
        hostname=hostname,
        ip=ip,
        role=role,
        os=os_,
        open_ports=ports,
        running_processes=procs,
        vulnerabilities=vulns or [],
        connections=[],
    )

def build_network() -> Dict[str, NetworkNode]:
    nodes = [
        _make_node("fw01",    "firewall-01",    "10.0.0.1",  "firewall",    "PAN-OS 10",    [22, 443],       ["pan-daemon"],            []),
        _make_node("dc01",    "dc-primary",     "10.0.1.10", "dc",          "Windows Server 2019", [53,389,445,636], ["lsass","dns"], ["CVE-2021-42278"]),
        _make_node("ws01",    "workstation-01", "10.0.2.11", "workstation", "Windows 10",   [445,3389],      ["explorer","outlook"],    ["CVE-2017-0144"]),
        _make_node("ws02",    "workstation-02", "10.0.2.12", "workstation", "Windows 10",   [445],           ["explorer","chrome"],     []),
        _make_node("ws03",    "workstation-03", "10.0.2.13", "workstation", "macOS 13",     [22],            ["safari","slack"],        []),
        _make_node("srv01",   "fileserver-01",  "10.0.3.20", "server",      "Windows Server 2016", [445,139,21], ["smb","ftp"],     ["CVE-2020-0796"]),
        _make_node("srv02",   "webserver-01",   "10.0.3.21", "server",      "Ubuntu 20.04", [80,443,22],     ["nginx","sshd"],          ["CVE-2021-41773"]),
        _make_node("db01",    "database-01",    "10.0.4.30", "server",      "Ubuntu 22.04", [5432,22],       ["postgres","sshd"],       []),
        _make_node("jump01",  "jumpbox-01",     "10.0.0.5",  "jumpbox",     "Ubuntu 20.04", [22,8443],       ["sshd","openvpn"],        []),
        _make_node("siem01",  "siem-server",    "10.0.5.50", "siem",        "CentOS 8",     [514,9200,5601], ["logstash","elastic"],    []),
    ]
    adj = {
        "fw01":  ["dc01","jump01","srv02"],
        "dc01":  ["fw01","ws01","ws02","ws03","srv01","db01"],
        "ws01":  ["dc01","srv01"],
        "ws02":  ["dc01","srv01","srv02"],
        "ws03":  ["dc01"],
        "srv01": ["dc01","ws01","ws02","db01"],
        "srv02": ["fw01","ws02","db01"],
        "db01":  ["srv01","srv02","dc01"],
        "jump01":["fw01","dc01"],
        "siem01":["dc01","fw01"],
    }
    node_map = {n.node_id: n for n in nodes}
    for nid, neighbors in adj.items():
        node_map[nid].connections = neighbors
    return node_map

class CyberSocEnvironment(Environment):
    """
    OpenEnv-compliant Cybersecurity Incident Response simulation.
    Features 3-task difficulty pipeline (Easy, Medium, Hard).
    """

    TASK_CONFIGS = [
        {
            "name": "triage_alerts",
            "max_steps": 15,
            "initial_infected": 1,
            "spread_enabled": False,
        },
        {
            "name": "contain_lateral_movement",
            "max_steps": 25,
            "initial_infected": 2,
            "spread_enabled": True,
        },
        {
            "name": "ransomware_response",
            "max_steps": 40,
            "initial_infected": 4,
            "spread_enabled": True,
        },
    ]

    def __init__(self):
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self.task_level = 0
        self._nodes: Dict[str, NetworkNode] = {}
        self._alerts: List[Alert] = []
        self._blocked_ips: List[str] = []
        self._forensics_collected: List[str] = []
        self._patches_applied: List[str] = []
        self._honeypots: List[str] = []
        self._episode_done = False
        self._rng = random.Random()
        self.active_score = 0.01

    def reset(self, task_id: str | None = None, **kwargs) -> CyberSocObservation:
        self._state = State(episode_id=str(uuid4()), step_count=0)
        # Cycle Task Level (1, 2, 3)
        self.task_level = (self.task_level % 3) + 1
        cfg = self.TASK_CONFIGS[self.task_level - 1]
        
        self._nodes = build_network()
        self._episode_done = False
        self._blocked_ips = []
        self._forensics_collected = []
        self._patches_applied = []
        self._honeypots = []
        self._alerts = []
        
        # Seed infection
        candidates = ["ws01", "ws02", "ws03", "srv01", "srv02"]
        infected = random.sample(candidates, cfg["initial_infected"])
        for nid in infected:
            self._nodes[nid].status = NodeStatus.INFECTED
            self._nodes[nid].running_processes.append("malware.exe")
            
        # Initial Alerts
        for nid in infected:
            self._alerts.append(Alert(
                alert_id=f"ALT-{len(self._alerts)+1:04d}",
                alert_type=AlertType.MALWARE,
                severity=Severity.CRITICAL,
                source_node=nid,
                description=f"Malware process detected on {nid}",
                ioc=["malware.exe"]
            ))
            
        self.active_score = 0.01
        return self._make_observation(0.0)

    def step(self, action: CyberSocAction) -> CyberSocObservation:
        self._state.step_count += 1
        cfg = self.TASK_CONFIGS[self.task_level - 1]
        
        reward_val, reason = self._apply_action(action)
        
        if cfg["spread_enabled"]:
            self._spread_threat()
            
        # New randomized alerts
        if random.random() < 0.3:
            infected_nodes = [n for n in self._nodes.values() if n.status == NodeStatus.INFECTED]
            if infected_nodes:
                src = random.choice(infected_nodes)
                self._alerts.append(Alert(
                    alert_id=f"ALT-{len(self._alerts)+1:04d}",
                    alert_type=AlertType.LATERAL,
                    severity=Severity.HIGH,
                    source_node=src.node_id,
                    description="Lateral movement signature detected"
                ))

        prev_score = self.active_score
        self._grade_task()
        
        # OpenEnv Reward is delta of progress
        reward = self.active_score - prev_score + reward_val
        
        done = self._state.step_count >= cfg["max_steps"]
        # DC compromised = game over
        if self._nodes["dc01"].status == NodeStatus.INFECTED:
            done = True
            
        self._episode_done = done
        return self._make_observation(reward)

    def _apply_action(self, action: CyberSocAction) -> Tuple[float, str]:
        atype = action.action_type
        target = action.target
        node = self._nodes.get(target)
        
        if atype == "isolate_node" and node:
            if node.status == NodeStatus.INFECTED:
                node.status = NodeStatus.ISOLATED
                return 0.2, "Successfully isolated threat"
            return -0.1, "False positive isolation"
            
        elif atype == "acknowledge_alert":
            alert = next((a for a in self._alerts if a.alert_id == target), None)
            if alert and not alert.acknowledged:
                alert.acknowledged = True
                return 0.05, "Alert acknowledged"
                
        elif atype == "kill_process" and node:
            proc = action.params.get("process", "")
            if proc in node.running_processes:
                node.running_processes.remove(proc)
                return 0.1, f"Killed process {proc}"
                
        return 0.0, "Action executed"

    def _spread_threat(self):
        new_infections = []
        for nid, node in self._nodes.items():
            if node.status == NodeStatus.INFECTED:
                for neighbor in node.connections:
                    if self._nodes[neighbor].status == NodeStatus.CLEAN and random.random() < 0.2:
                        new_infections.append(neighbor)
        for nid in new_infections:
            self._nodes[nid].status = NodeStatus.INFECTED
            self._nodes[nid].running_processes.append("malware.exe")

    def _clamp_score(self, score: float) -> float:
        """Ensure scores are strictly between 0.0 and 1.0 per validator requirements."""
        return max(0.01, min(0.99, score))

    def _grade_task(self):
        """Deterministic grading progression with 0.01-0.99 clamping."""
        total_nodes = len(self._nodes)
        clean = sum(1 for n in self._nodes.values() if n.status != NodeStatus.INFECTED)
        
        if self.task_level == 1:
            # Triage: fractional alerts acknowledged
            acked = sum(1 for a in self._alerts if a.acknowledged)
            raw_score = acked / len(self._alerts) if self._alerts else 1.0
            self.active_score = self._clamp_score(raw_score)
        elif self.task_level == 2:
            # Containment: proportion of network uninfected
            raw_score = clean / total_nodes
            self.active_score = self._clamp_score(raw_score)
        elif self.task_level == 3:
            # Ransomware: Proportion clean AND non-isolated (preserving business uptime)
            functional_clean = sum(1 for n in self._nodes.values() if n.status == NodeStatus.CLEAN)
            raw_score = functional_clean / total_nodes
            self.active_score = self._clamp_score(raw_score)

    def _make_observation(self, reward: float) -> CyberSocObservation:
        clean = sum(1 for n in self._nodes.values() if n.status != NodeStatus.INFECTED)
        total = len(self._nodes)
        
        return CyberSocObservation(
            step=self._state.step_count,
            alerts=self._alerts[-20:],
            network_nodes=list(self._nodes.values()),
            active_connections=[],
            threat_intel=["Feed: APT groups use 445 for move."],
            available_actions=VALID_ACTIONS,
            incident_summary=f"Infected: {total-clean}",
            time_elapsed=0.0,
            containment_score=clean/total,
            spread_risk=0.5 if (total-clean) > 2 else 0.1,
            task_level=self.task_level,
            task_score=self.active_score,
            reward=float(reward),
            done=bool(self._episode_done)
        )

    @property
    def state(self) -> State:
        return self._state
