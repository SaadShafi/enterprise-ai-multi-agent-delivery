"""Chooses the model strategy served by /v1/predict."""

from agentteam.adapters.strategies.baseline import BaselineStrategy
from agentteam.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return BaselineStrategy()
