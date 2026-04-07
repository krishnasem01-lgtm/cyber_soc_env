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


def main(host: str = "0.0.0.0", port: int = 8000):
    """
    Entry point for direct execution via uv run or python -m.
    """
    import uvicorn
    import os
    
    # Check for port env var for deployment flexibility
    port = int(os.getenv("PORT", port))
    
    uvicorn.run(app, host=host, port=port)


if __name__ == '__main__':
    main()
