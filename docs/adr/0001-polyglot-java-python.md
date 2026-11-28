# ADR 0001: Java for the enterprise service, Python for models

**Status:** Accepted

## Context

Multi-Agent Software Delivery Team needs both state-of-the-art ML tooling and enterprise-grade integration,
security and operability.

## Decision

Python owns training, evaluation and inference (LangGraph agents: PM, Architect, Developer, QA, Reviewer, Feature request in; spec, code, tests and PR out).
Java owns the public API, security, workflows and integration (Spring AI version of the workflow for enterprise comparison, Tool APIs the agents call (repo, tickets, CI)).
They communicate over a versioned HTTP contract (`POST /v1/predict`) and, where
streaming is needed, Kafka events with a schema registry. Lead language for this project:
**Python**.

## Consequences

- Each side uses its strongest ecosystem; no logic is written twice.
- The contract must be versioned and tested on both sides.
- Two build toolchains in CI (Gradle and uv).
