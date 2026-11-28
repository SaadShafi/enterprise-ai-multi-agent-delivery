"""Delivery endpoints."""

from __future__ import annotations

import os
import tempfile
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from agentteam.agents.llm import llm_from_env
from agentteam.agents.state import CheckpointStore
from agentteam.agents.supervisor import Supervisor


@lru_cache(maxsize=1)
def supervisor() -> Supervisor:
    root = os.environ.get("ML_CHECKPOINT_DIR") or tempfile.mkdtemp(prefix="deliveries-")
    return Supervisor(llm_from_env(), CheckpointStore(Path(root)))


class StartIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature_request: str = Field(min_length=10, max_length=5_000)


class ApproveIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    gate: Literal["spec", "release"]


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1/deliveries")

    @router.post("")
    def start(body: StartIn) -> dict[str, object]:
        return asdict(supervisor().start(body.feature_request))

    @router.post("/{delivery_id}/approve")
    def approve(delivery_id: str, body: ApproveIn) -> dict[str, object]:
        if not delivery_id.isalnum():
            raise HTTPException(status_code=422, detail="invalid delivery id")
        try:
            return asdict(supervisor().approve(delivery_id, body.gate))
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail="delivery not found") from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @router.get("/{delivery_id}")
    def get(delivery_id: str) -> dict[str, object]:
        if not delivery_id.isalnum():
            raise HTTPException(status_code=422, detail="invalid delivery id")
        try:
            return asdict(supervisor().store.load(delivery_id))
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail="delivery not found") from exc

    return router
