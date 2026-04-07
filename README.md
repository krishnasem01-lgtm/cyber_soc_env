---
title: CyberSoc IR Environment
emoji: 🛡️
colorFrom: indigo
colorTo: blue
sdk: docker
app_port: 8000
pinned: true
license: bsd-3-clause
---

# 🛡️ CyberSoc IR Environment (Professional SOC Simulator)

> [!IMPORTANT]
> **This simulation models the complexity and stochastic nature of enterprise cybersecurity operations.** It is designed specifically for evaluating and training autonomous SOC (Security Operations Center) agents in real-world incident response workflows.

The **CyberSoc Incident Response Environment** is a high-fidelity, [OpenEnv](https://github.com/meta-pytorch/OpenEnv)-compliant simulation that bridges the gap between traditional "toy" security environments and actual corporate infrastructure. Built on a RESTful FastAPI backbone, it allows for seamless interaction between AI agents and simulated network assets.

---

## 🏛️ System Architecture & Process Flow

The environment expects agents to adhere to the standard **NIST/SANS Incident Response Lifecycle**. The data flow between the AI agent and the environment follows a strictly typed request-response architecture.

### 1. High-Level Architecture
```mermaid
graph TD
    A[Autonomous SOC Agent] -->|CyberSocAction| B[OpenEnv Python Client]
    B -->|REST/JSON Payload| C[FastAPI Response Server]
    C -->|Environment Tick| D[CyberSocEnvironment Logic]
    D -->|Lateral Spread Logic| E[Node Topology & Graph]
    D -->|SIEM Log Engine| F[Alert Generation]
    F -->|Observation Object| B
    B -->|Typed Pydantic Model| A
```

### 2. Standard Operating Procedure (SOP)
```mermaid
graph LR
    A[Detection] -->|Triage| B[Containment]
    B -->|Investigation| C[Eradication]
    C -->|Recovery| D[Post-Incident Audit]
    D -->|Continuous Monitoring| A
```

- **Detection**: Monitoring the `alerts` stream for malware signatures and lateral movement.
- **Triage**: Using `acknowledge_alert` to manage the SIEM queue and prioritize critical nodes.
- **Containment**: Implementing `isolate_node` or `block_ip` to halt the spread of threat actors.
- **Eradication**: Performing `kill_process` or `wipe_node` to remove the root cause.
- **Recovery**: Restoring services via `restore_node` after compliance and patching.

---

## 📉 The Mathematics of Cyber-Warfare

> [!TIP]
> Understanding the underlying stochastic engine is key to achieving a high score.

The environment is driven by non-linear behavioral models. Every step (tick) is calculated using the following primary formal definitions:

### A. Lateral Spread Probability ($P_{\text{inf}}$)
The probability that a threat spreads from an infected node $i$ to a clean, connected neighbor $j$ at time $t$ is defined as:

$$P_{\text{inf}}(j)_{t} = \mathbb{1}_{\{\text{connected}(i,j), \text{status}(i)=\text{inf}\}} \cdot \alpha \cdot \prod_{k \in \text{Defenses}(j)} (1 - \gamma_k)$$

Where:
- $\alpha = 0.20$ (Base Infection Rate)
- $\gamma_k$ = Mitigation efficiency of defense $k$ (e.g., firewall policy, MFA).

### B. Task-Specific Performance Metrics ($G_{\text{task}}$)
The environment cycles through three difficulty levels, each with its own objective function $G \in [0, 1]$:

| Level | Objective Function | Logic |
| :--- | :--- | :--- |
| **Easy (Triage)** | $G_1 = \frac{\sum_{a \in A} \mathbb{1}_{\text{acked}(a)}}{|A|}$ | Proportion of SIEM alerts correctly acknowledged. |
| **Medium (Containment)** | $G_2 = \frac{\sum_{n \in N} \mathbb{1}_{\text{clean}(n)}}{|N|}$ | Proportion of total network assets remaining uninfected. |
| **Hard (Ransomware)** | $G_3 = \frac{\sum_{n \in N} \mathbb{1}_{\text{clean}(n) \cap \neg \text{isolated}(n)}}{|N|}$ | Business Uptime: Assets that are both clean and functional. |

### C. Composite Reward Logic ($R_{\text{step}}$)
The scalar reward provided at each step is the sum of the task-progress delta and discrete action bonuses:

$$R_{\text{total}} = (G_{t} - G_{t-1}) + \Gamma_{\text{action}} - \Phi_{\text{penalty}}$$

- **Action Bonus ($\Gamma$):** $+0.20$ for isolating a verified threat; $+0.10$ for successful process kill; $+0.05$ for SIEM triage.
- **Violation Penalty ($\Phi$):** $-0.10$ for false-positive isolations (cleaning crew error).

---

## 🎯 Task Tiers & Difficulty Pipeline

| Task ID | Level | Max Steps | Initial Infected | Spread Logic | Primary Goal |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `triage_alerts` | 1 | 15 | 1 | Disabled | Clear the SIEM dashboard. |
| `contain_lateral` | 2 | 25 | 2 | Enabled | Stop the spread to critical SRVs. |
| `ransomware_res` | 3 | 40 | 4 | Enabled | Preserve DC uptime and restore ws01-ws03. |

---

## 🛠️ The Professional Action Dictionary (16 Commands)

The agent has access to 16 professional-grade IR actions. Each action requires a `target` (node_id or alert_id) and an optional `params` dictionary.

### 🛡️ 1. Containment & Perimeter Defense
- **`isolate_node`**: Physically disconnects the host from all graph neighbors. **Required** to stop ransomware encryption.
- **`block_ip`**: Updates the central firewall (`fw01`) to drop packets from a specific external IP listed in the `ioc`.
- **`unblock_ip`**: Removes IP-based restrictions.
- **`restore_node`**: Re-establishes network connectivity for an isolated host.

### 🔍 2. Analysis & Digital Forensics
- **`acknowledge_alert`**: Marks an alert as triaged. Direct impact on Task 1 score.
- **`escalate_alert`**: Flags a triage item for L2 analysis.
- **`scan_node`**: Executes a deep EDR memory scan. Reveals `INFECTED` tags for stealthy malware.
- **`collect_forensics`**: Downloads log bundles (`syslog`, `evtx`). Returns list of running processes.
- **`snapshot_node`**: Creates a forensic image for post-incident review (zero reward, high info).

### 💉 3. Eradication & Remediation
- **`kill_process`**: Targets a specific malicious binary name (found via forensics).
- **`patch_vulnerability`**: Permanently removes a listed `CVE` from a node, reducing spread risk by 15%.
- **`wipe_node`**: Zeroes out the drive and re-images from baseline. Node must be isolated first!
- **`reset_credentials`**: Invalidates AD session tokens. Use when `dc01` shows compromise attempts.

### 🧱 4. Proactive Hardening
- **`deploy_honeypot`**: Sets up a decoy node. Diverts lateral movement probability.
- **`revoke_token`**: Specific to cloud IAM-style scenarios.
- **`enable_mfa`**: Increases node resistance factor $\gamma$.

---

## 🌐 Enterprise Topology (The Battlefield)

The simulation runs on a logical 10-node enterprise network graph with layered security zones.

| Node ID | IP Address | Role | Operating System | Criticality |
| :--- | :--- | :--- | :--- | :--- |
| **dc01** | `10.0.1.10` | AD Domain Controller | Windows Server 2019 | **ULTRA** |
| **fw01** | `10.0.0.1` | Perimeter Firewall | PAN-OS 10.x | High |
| **srv01** | `10.0.3.20` | File Storage | Windows Server 2016 | High |
| **db01** | `10.0.4.30` | Production Database | Ubuntu 22.04 | High |
| **ws01-03** | `10.0.2.x` | Staff Workstations | Windows 10 / macOS | Medium |
| **jump01** | `10.0.0.5` | Management Portal | Ubuntu 20.04 | Medium |
| **siem01** | `10.0.5.50` | SOC Monitoring Hub | CentOS 8 | High |

---

## 🤖 Data Schemas (Reference)

### Observation Schema (`CyberSocObservation`)
```json
{
  "step": 5,
  "alerts": [
    {
      "alert_id": "ALT-001",
      "severity": "critical",
      "alert_type": "lateral_movement",
      "description": "Pivot detected from ws01 to dc01"
    }
  ],
  "network_nodes": [
    {
      "node_id": "ws01",
      "status": "infected",
      "running_processes": ["malware.exe", "lsass.exe"]
    }
  ],
  "containment_score": 0.82,
  "spread_risk": 0.45,
  "task_score": 0.90,
  "reward": 0.15
}
```

### Action Schema (`CyberSocAction`)
```json
{
  "action_type": "isolate_node",
  "target": "ws01",
  "params": {}
}
```

---

## 🚀 Deployment & Local Testing

### 📦 Prerequisites
- **Python 3.10+**
- **Docker Desktop** (for containerized evaluation)
- **`uv`** (Recommended package manager)

### 🛠️ Quick Start
1. **Synchronize Dependencies**:
   ```bash
   uv sync
   ```

2. **Run Local Server**:
   ```bash
   uv run server
   ```

3. **Execute Baseline Evaluation**:
   ```bash
   $env:PYTHONUTF8=1; uv run python inference.py
   ```

### 🛰️ Hugging Face Space
This environment is fully integrated with Hugging Face Hub for direct deployment and competition leaderboards:  
[🛡️ CyberSoc IR Space](https://huggingface.co/spaces/Krushna-extreme/cyber_soc_env)

---

*This environment was developed for the OpenEnv Cybersecurity Competition to evaluate the next generation of Autonomous SOC Agents.*
