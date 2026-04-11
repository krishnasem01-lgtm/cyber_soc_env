import requests
import time
import subprocess
import os
import sys

def test_environment(env_name, port, project_dir):
    print(f"\n>>> TESTING {env_name} on port {port}...")
    
    # Start server
    cmd = [
        sys.executable, 
        os.path.join(project_dir, "server", "app.py"), 
        "--port", str(port)
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{project_dir};{os.path.join(project_dir, 'server')}"
    
    process = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for server to start
    time.sleep(5)
    
    try:
        # Test Reset
        url = f"http://127.0.0.1:{port}/openenv/reset"
        print(f"Sending POST to {url}...")
        response = requests.post(url, json={}, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            obs = data.get("observation", {})
            print(f"SUCCESS: Received 200 OK")
            print(f"Fields found: {list(data.keys())}")
            print(f"Observation fields: {list(obs.keys())}")
            
            # Check for critical fields
            required = ["reward", "done", "observation"]
            missing = [f for f in required if f not in data]
            if missing:
                print(f"FAILED: Missing fields in ResetResponse: {missing}")
            else:
                print(f"PASSED: schema is valid.")
        else:
            print(f"FAILED: Server returned {response.status_code}")
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"EXCEPTION: {e}")
    finally:
        process.terminate()
        print(f"Server {env_name} shut down.")

if __name__ == "__main__":
    # Project paths
    base_dir = "d:/OpenEnv"
    soc_dir = os.path.join(base_dir, "cyber_soc_env")
    forge_dir = os.path.join(base_dir, "codeforge_pro_env")
    
    test_environment("Cyber SOC", 8001, soc_dir)
    test_environment("CodeForge Pro", 8002, forge_dir)
