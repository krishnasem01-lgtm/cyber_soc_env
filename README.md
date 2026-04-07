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

# 🛡️ CyberSoc IR Environment: A Professional SOC Simulator

> [!IMPORTANT]
> **This simulation models the complexity and stochastic nature of enterprise cybersecurity operations.** It is designed specifically for evaluating and training autonomous SOC (Security Operations Center) agents in real-world incident response workflows.

---

## 🏛️ 1. Environment Overview and Motivation

### Overview
The **CyberSoc Incident Response Environment** is a high-fidelity, [OpenEnv](https://github.com/meta-pytorch/OpenEnv)-compliant simulation that bridges the gap between traditional "toy" security environments and actual corporate infrastructure. Built on a RESTful FastAPI backbone, it allows for seamless interaction between AI agents and simulated network assets across a multi-stage attack lifecycle.

### Motivation
As enterprise networks grow in complexity, the volume of security alerts has far outpaced the capacity of human SOC analysts. Traditional rule-based automation is effective but brittle against novel or multi-stage attacks. The **CyberSoc IR Environment** provides a standardized training ground for **Autonomous SOC Agents** capable of reasoning through complex observations—such as lateral movement, ransomware encryption, and credential stuffing—to perform effective, high-precision remediation (containment, eradication, and recovery) in real-time.

---

## 🔍 2. POMDP Formalism (Environment Specification)

The environment is strictly formalized as a **Partially Observable Markov Decision Process (POMDP)**, defined by the tuple $(S, A, T, R, \Omega, O)$:

### 🪐 State Space ($S$)
The state $s_t \in S$ consists of the full node graph $G(V, E)$, where $V$ are the 10 enterprise nodes and $E$ represent internal connectivity. Each node $v \in V$ contains hidden attributes such as `infected_status` and `compliance_factor`.

### 🛠️ Action Space ($A$)
The action space $A$ is discrete and structured as `(action_type, target, params)`. The agent has access to **16 professional IR actions**:

| Action Class | Action Types |
| :--- | :--- |
| **Containment** | `isolate_node`, `block_ip`, `revoke_token`, `unblock_ip` |
| **Analysis** | `scan_node`, `collect_forensics`, `acknowledge_alert`, `snapshot_node` |
| **Remediation** | `kill_process`, `patch_vulnerability`, `wipe_node`, `reset_credentials` |
| **Hardening** | `deploy_honeypot`, `enable_mfa`, `restore_node`, `escalate_alert` |

### 📈 Transition Function ($T$)
The transition $T(s_{t+1}|s_t, a_t)$ is stochastic, governed by the **Lateral Spread Probability** ($P_{spread}$), which is calculated for every node $j$ connected to an infected neighbor $i$:

$$P_{\text{inf}}(j)_{t+1} = \mathbb{1}_{\{\text{connected}(i,j), \text{status}(i)=\text{inf}\}} \cdot [\alpha + (\beta \cdot V_j) - \gamma(R_j)]$$

**Explanation of Variables:**
- $\alpha = 0.20$ (**Base Rate**): The constant factor representing typical unsecured exposure.
- $\beta = 0.15$ (**Vulnerability Multiplier**): Increases spread risk if $V_j$ (CVE) exists on node $j$.
- $\gamma$ (**Mitigation Factor**): Represents the node's resistance based on OS hardening and active `patch_vulnerability` actions.

### 💰 Reward Function ($R$)
The global reward for any step $t$ is a composite of task progression and atomic action quality:

$$R_{\text{total}} = \underbrace{(G_{t} - G_{t-1})}_{\text{Progress Delta}} + \underbrace{\sum \Gamma_{\text{action}}}_{\text{Bonus Metrics}} - \underbrace{\sum \Phi_{\text{penalty}}}_{\text{Operational Cost}}$$

**Explanation of Engineering:**
- **$\Delta G$**: The change in the task-specific success metric (0.0–1.0).
- **$\Gamma$**: Instant rewards for "High-Impact" actions (e.g., $+0.20$ for isolating a verified threat).
- **$\Phi$**: Penalties for "Operational Failures" (e.g., $-0.10$ for false-positive isolation, which disrupts business flow).

### 👁️ Observation Space ($\Omega$) and Function ($O$)
The agent does not see the full state $s_t$. Instead, it receives an observation $o_t \in \Omega$ (via the $O$ function) containing noisy SIEM alerts and partial node statistics. Stealthy infections are only revealed via `scan_node` or `collect_forensics` actions.

---

## 🎯 3. Task Tiers and Difficulty Pipeline

| Task ID | Level | Objective Strategy | Expected Difficulty |
| :--- | :--- | :--- | :--- |
| **`triage_alerts`** | Easy | **SIEM Queue Management**: Agents must filter noise and acknowledge genuine malware alerts. | **Low**: High alert signal-to-noise ratio. |
| **`contain_lateral`**| Medium | **Pivot Prevention**: Priority is stopping movement *before* the attacker reaches the `dc01` zone. | **Moderate**: Requires rapid analysis of node connections. |
| **`ransomware_res`**| Hard | **Eradication & Recovery**: The network is 40% compromised; agents must restore uptime while eradicating threats. | **High**: Business continuity vs. Isolation trade-off. |

---

## 📈 4. Benchmark vs. Baselines (Performance Analysis)

To evaluate the complexity of the CyberSoc Environment, we compare our **Master Offline IR Heuristic** (Rule-Based) against a **Random Action** baseline. This highlights the "Best Baseline" target that an RL or LLM agent must exceed.

| Agent Model | Task 1: Triage | Task 2: Containment | Task 3: Ransomware | Average Score |
| :--- | :--- | :--- | :--- | :--- |
| **Random Action Agent** | 0.02 | 0.10 | 0.05 | 0.06 |
| **Master Offline Heuristic (Best Baseline)** | **1.00** | **0.60** | **0.50** | **0.70** |

### Why the Best Baseline Outperforms:
1. **Domain Knowledge**: The heuristic prioritizes `acknowledge_alert` for Task 1, which directly drives the score.
2. **Deterministic Response**: It uses a strict "If Infected $\implies$ Isolate" rule that prevents lateral movement faster than a stochastic agent.
3. **Efficiency**: By targeting the underlying `malware.exe` process once forensics are gathered, it achieves surgical remediation.

> [!TIP]
> **LLM-Driven Agents** (using Qwen/Qwen2.5-72B-Instruct or similar) are expected to exceed the **0.70 Average Baseline** by utilizing the `threat_intel` and reasoning through the `description` field to anticipate pivots before they occur.

---

## 🧠 5. Recommended Approach: LLM-Driven ReAct Loop

For high-performance submissions, agents should use a **Reasoning-Action (ReAct)** cognitive model. This approach leverages the semantic depth of the observations.

### The "Explainable IR" Approach:
1. **Sense**: Parse the JSON `alerts` and `network_nodes`.
2. **Reason**: The LLM analyzes the `description` and `threat_intel` fields.
    - *Example*: "Pivot detected to ws01" + "ws01 is connected to srv01" $\implies$ "Candidate ws01 for isolation."
3. **Act**: The agent emits a single structured `CyberSocAction`.
4. **Refine**: Observe the `reward` (feedback) to update the next reasoning step.

```mermaid
graph TD
    A[JSON Observation] --> B[LLM Reasoning Block]
    B -->|Chain of Thought| C[Strategic Decision]
    C -->|Structured JSON| D[CyberSocAction]
    D --> E[Environment Reward/Feedback]
    E -->|Reinforcement| B
```

---

## 🌐 6. Enterprise Topology Map

The simulation executes on a 10-node zone-based enterprise graph.

| Zone | Node ID | Operating System | Criticality | Role |
| :--- | :--- | :--- | :--- | :--- |
| **Identity** | **dc01** | Windows Server 2019 | **ULTRA** | Domain Controller |
| **Edge** | **fw01** | PAN-OS 10.x | High | Perimeter Firewall |
| **Data** | **db01** | Ubuntu 22.04 | High | Production SQL |
| **User** | **ws01-03** | Windows 10 / macOS | Medium | Staff Endpoints |
| **App** | **srv01-02**| Windows / Ubuntu | High | File/Web Services |

---

## 🚀 7. Setup and Usage Instructions

### 📦 Prerequisites
- **Python 3.10+**
- **Docker Desktop** (Required for evaluaton)
- **`uv`** (Recommended package manager)

### 🛠️ Execution Commands
1. **Synchronize Environment**:
   ```bash
   uv sync
   ```
2. **Start Host Server**:
   ```bash
   uv run server
   ```
3. **Execute Evaluator**:
   ```bash
   # Evaluation will cycle through all 3 tasks automatically
   $env:PYTHONUTF8=1; uv run python inference.py
   ```

---

*This environment was developed for the OpenEnv Cybersecurity Competition to evaluate the next generation of Autonomous SOC Agents.*
