# Copyright (c) Meta Platforms, Inc. and affiliates.
# All rights reserved.

"""Cyber Soc Env Environment Client."""

from typing import Dict, Any
from openenv.core import EnvClient
from openenv.core.client_types import StepResult
from openenv.core.env_server.types import State

try:
    from models import CyberSocAction, CyberSocObservation
except ImportError:
    from .models import CyberSocAction, CyberSocObservation


class CyberSocEnv(
    EnvClient[CyberSocAction, CyberSocObservation, State]
):
    """
    Client for the Cyber Soc IR Environment.
    Handles serialization of complex IR Action/Observation types.
    """

    def _step_payload(self, action: CyberSocAction) -> Dict[str, Any]:
        """
        Convert CyberSocAction to JSON payload for step message.
        """
        return action.model_dump()

    def _parse_result(self, payload: Dict[str, Any]) -> StepResult[CyberSocObservation]:
        """
        Parse server response into StepResult[CyberSocObservation].
        """
        obs_data = payload.get("observation", {})
        
        # Merge top-level env-server fields into observation for client convenience
        obs_data["done"] = payload.get("done", False)
        obs_data["reward"] = payload.get("reward", 0.0)
        
        observation = CyberSocObservation(**obs_data)

        return StepResult(
            observation=observation,
            reward=payload.get("reward"),
            done=payload.get("done", False),
        )

    def _parse_state(self, payload: Dict[str, Any]) -> State:
        """
        Parse server response into State object.
        """
        return State(
            episode_id=payload.get("episode_id"),
            step_count=payload.get("step_count", 0),
        )
