# Copyright (c) Meta Platforms, Inc. and affiliates.
# All rights reserved.

"""
FastAPI application for the Cyber Soc Env Environment.
"""

try:
    from openenv.core.env_server.http_server import create_app
except Exception as e:
    raise ImportError(
        "openenv is required for the web interface. Install dependencies with '\n    uv sync\n'"
    ) from e

try:
    from models import CyberSocAction, CyberSocObservation
    from server.cyber_soc_env_environment import CyberSocEnvironment
except ImportError:
    from ..models import CyberSocAction, CyberSocObservation
    from .cyber_soc_env_environment import CyberSocEnvironment


# Create the app with web interface and README integration
app = create_app(
    CyberSocEnvironment,
    CyberSocAction,
    CyberSocObservation,
    env_name="cyber_soc_env",
    max_concurrent_envs=1,
)
# --- TASK DISCOVERY ---
@app.get("/tasks")
async def get_all_tasks():
    return CyberSocEnvironment.list_tasks()

@app.get("/v1/tasks")
async def get_v1_tasks():
    return CyberSocEnvironment.list_tasks()

# --- PLATFORM COMPATIBILITY ALIASES ---
@app.post("/openenv/reset")
async def openenv_reset(request: dict = None):
    """Alias for platform compliance."""
    from openenv.core.env_server.types import ResetRequest
    from openenv.core.env_server.serialization import serialize_observation
    req = ResetRequest.model_validate(request or {})
    env = CyberSocEnvironment()
    try:
        obs = env.reset(**req.model_dump(exclude_unset=True))
        return serialize_observation(obs)
    finally:
        env.close()

@app.post("/openenv/step")
async def openenv_step(request: dict):
    """Alias for platform compliance."""
    from openenv.core.env_server.types import StepRequest
    from openenv.core.env_server.serialization import deserialize_action, serialize_observation
    req = StepRequest.model_validate(request)
    action = deserialize_action(req.action, CyberSocAction)
    env = CyberSocEnvironment()
    try:
        obs = env.step(action) 
        return serialize_observation(obs)
    finally:
        env.close()

def main():
    """Entry point for direct execution."""
    import uvicorn
    import argparse
    import os

    parser = argparse.ArgumentParser(description="CyberSoc Environment Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", 8000)), help="Port to bind to")
    args = parser.parse_args()

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == '__main__':
    main()
