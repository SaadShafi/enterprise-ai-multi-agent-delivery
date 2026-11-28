"""ASGI entry point: `uvicorn agentteam.main:app`."""

from agentteam.adapters.api.app import create_app

app = create_app()
