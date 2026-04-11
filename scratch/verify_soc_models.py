import sys
from pathlib import Path

# Add cyber_soc_env to path
sys.path.append(str(Path("d:/OpenEnv/cyber_soc_env/server")))
sys.path.append(str(Path("d:/OpenEnv/cyber_soc_env")))

try:
    from models import CyberSocObservation
    import json

    # Test initialization with minimum required fields
    obs = CyberSocObservation(
        step=0,
        alerts=[],
        network_nodes=[],
        active_connections=[],
        threat_intel=[],
        available_actions=[],
        incident_summary="Initial state",
        time_elapsed=0.0,
        containment_score=0.99,
        spread_risk=0.0,
        task_level=1,
        task_score=0.01,
        reward=0.0,
        done=False
    )
    
    # Test serialization
    dump = obs.model_dump()
    print(f"SUCCESS: Serialized CyberSocObservation: {json.dumps(dump, indent=2)}")

except Exception as e:
    print(f"FAILED: {e}")
    import traceback
    traceback.print_exc()
