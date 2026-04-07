import asyncio
import os
import json
import textwrap
import inspect
import time
import traceback
from typing import List, Optional, Dict
from openai import OpenAI

# Standalone imports
from client import CyberSocEnv
from models import CyberSocAction, NodeStatus, Severity

# Configuration from Environment Variables
API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY") or "dummy"
IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME") # For docker-based evaluation

MAX_STEPS = 25
TEMPERATURE = 0.0
MAX_TOKENS = 150

SYSTEM_PROMPT = textwrap.dedent(
    """
    You are an Incident Response (IR) AI agent for a corporate network.
    You receive alerts and network state observations. Your goal is to triage alerts and contain threats.
    
    Available Actions:
    - acknowledge_alert (target: alert_id)
    - escalate_alert (target: alert_id)
    - isolate_node (target: node_id) - Quarantine a compromised node.
    - kill_process (target: node_id, params: {"process": "..."})
    - collect_forensics (target: node_id)
    - patch_vulnerability (target: node_id, params: {"vuln": "..."})
    
    You MUST respond with exactly one JSON action object:
    {"action_type": "isolate_node", "target": "ws01", "params": {}}
    """
).strip()

def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    error_val = error if error else "null"
    done_val = str(done).lower()
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )

def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={rewards_str}", flush=True)

def get_model_action(llm_client: OpenAI, obs: Dict) -> tuple[Dict, Optional[str]]:
    """
    Attempts to get JSON action from LLM. Falls back to IR Heuristic on failure.
    """
    obs_str = json.dumps(obs, default=lambda x: x.dict() if hasattr(x, 'dict') else str(x))
    user_prompt = f"Observation: {obs_str}\nProvide your IR action in JSON."
    
    action_payload = {"action_type": "acknowledge_alert", "target": "all", "params": {}}
    error_msg = None

    try:
        response = llm_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
        )
        content = response.choices[0].message.content.strip()
        
        # Clean markdown wrappers
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
            
        action_payload = json.loads(content)
    except Exception as e:
        error_msg = f"{type(e).__name__}"
        
        # MASTER OFFLINE IR HEURISTIC (Professional Baseline)
        alerts = obs.get("alerts", [])
        nodes = obs.get("network_nodes", [])
        
        # 1. Acknowledge unacked alerts first
        unacked = [a for a in alerts if not a.get("acknowledged")]
        if unacked:
            action_payload = {"action_type": "acknowledge_alert", "target": unacked[0]["alert_id"], "params": {}}
        else:
            # 2. Isolate nodes that are INFECTED status
            infected = [n for n in nodes if n.get("status") == "infected"]
            if infected:
                action_payload = {"action_type": "isolate_node", "target": infected[0]["node_id"], "params": {}}
            else:
                action_payload = {"action_type": "acknowledge_alert", "target": "none", "params": {}}
                
    return action_payload, error_msg

async def run_episode(client: CyberSocEnv, task_name: str):
    log_start(task=task_name, env="cyber_soc_env", model=MODEL_NAME)
    llm_client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    try:
        print(f"[DEBUG] Resetting environment for task: {task_name}", flush=True)
        result = await client.reset()
        done = False
        steps_taken = 0
        rewards = []
        final_score = 0.0
        
        while not done and steps_taken < MAX_STEPS:
            steps_taken += 1
            obs = result.observation
            
            # Prepare observation subset for LLM to stay within context
            obs_dict = {
                "alerts": [a.model_dump() for a in obs.alerts],
                "network_nodes": [n.model_dump() for n in obs.network_nodes],
                "summary": obs.incident_summary,
                "containment": obs.containment_score
            }
            
            action_payload, error = get_model_action(llm_client, obs_dict)
            
            action = CyberSocAction(**action_payload)
            action_json = json.dumps(action_payload).replace(" ", "")
            
            result = await client.step(action)
            
            reward = result.reward or 0.0
            done = result.observation.done
            final_score = result.observation.task_score
            rewards.append(reward)
            
            log_step(step=steps_taken, action=action_json, reward=reward, done=done, error=error)
            
        success = final_score >= 0.5
        log_end(success=success, steps=steps_taken, score=final_score, rewards=rewards)
        
    except Exception as e:
        print(f"[DEBUG] Episode failed: {e}", flush=True)
        traceback.print_exc()
        log_end(success=False, steps=0, score=0.0, rewards=[])

async def main():
    try:
        if IMAGE_NAME:
            print(f"[DEBUG] Using Docker image: {IMAGE_NAME}", flush=True)
            client_factory = lambda: CyberSocEnv.from_docker_image(IMAGE_NAME)
        else:
            print("[DEBUG] Connecting to localhost:8000", flush=True)
            client_factory = lambda: CyberSocEnv(base_url="http://localhost:8000")
            
        tasks = ["triage_alerts", "contain_lateral", "ransomware_response"]
        
        # Robust client initialization with retry logic
        factory_res = client_factory()
        if inspect.isawaitable(factory_res):
            client_instance = await factory_res
        else:
            client_instance = factory_res

        # Connection retry loop for environment startup
        max_retries = 5
        retry_delay = 3
        connected = False
        
        for attempt in range(max_retries):
            try:
                print(f"[DEBUG] Attempting to connect to environment (Attempt {attempt + 1}/{max_retries})...", flush=True)
                async with client_instance as client:
                    connected = True
                    for t_name in tasks:
                        await run_episode(client, t_name)
                    break # Exit loop after successful run
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"[DEBUG] Connection failed: {e}. Retrying in {retry_delay}s...", flush=True)
                    await asyncio.sleep(retry_delay)
                else:
                    print(f"[ERROR] Max retries reached. Could not connect to environment: {e}", flush=True)
                    raise

        if not connected:
            print("[ERROR] Failed to run tasks due to connection issues.", flush=True)

    except Exception as e:
        print(f"[FATAL] Unhandled exception in main: {e}", flush=True)
        traceback.print_exc()
        exit(1)

if __name__ == "__main__":
    asyncio.run(main())
