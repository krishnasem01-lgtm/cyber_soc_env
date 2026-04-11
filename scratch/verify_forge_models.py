import sys
from pathlib import Path

# Add codeforge_pro_env to path
sys.path.append(str(Path("d:/OpenEnv/codeforge_pro_env")))

try:
    from models import CodeForgeObservation, Difficulty
    import json

    # Test initialization
    obs = CodeForgeObservation(
        task_id="easy_review",
        difficulty=Difficulty.EASY,
        message="Test goal",
        current_file="main.py",
        file_snapshot="{}",
        console_output="Ready",
        progress=0.0,
        reward=0.0,
        done=False,
        available_actions=["review_code"],
        step_count=0
    )
    
    # Test serialization
    dump = obs.model_dump()
    print(f"SUCCESS: Serialized observation: {json.dumps(dump, indent=2)}")

except Exception as e:
    print(f"FAILED: {e}")
    import traceback
    traceback.print_exc()
