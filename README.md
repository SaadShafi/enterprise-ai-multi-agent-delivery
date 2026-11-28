# Multi-Agent Software Delivery Team

[![Java CI](https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 15 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **Agentic AI** - Lead language: **Python**

PM, Architect, Developer, QA and Reviewer agents that turn a feature request into a spec, code, tests and a pull request, with human approval gates.

## What's implemented

### Python agent team (`agents/`)
A **supervisor state machine** (Mediator + State patterns) that runs five role agents:

| Agent | Produces |
| --- | --- |
| Product Manager | User story, acceptance criteria and examples parsed from the feature request |
| Architect | Module design: function signature, file layout, constraints |
| Developer | Implementation code (LLM via `LlmPort`, or the offline template library) |
| QA | A pytest suite generated from the acceptance examples, **executed in a sandbox** |
| Reviewer | Static review: AST parse, banned imports and calls (`os`, `subprocess`, `socket`, `eval`, `exec`), size limits |

- **Human-in-the-loop gates**: execution pauses for approval of the **spec** and of the **final change set**
- **Bounded loops**: a failed test run or review sends feedback to the Developer, up to `max_iterations`, inside a **call budget**
- **Checkpoints** (Memento pattern): the full state is saved as JSON after every step. Runs can be resumed, inspected or audited
- **Sandboxed execution**: generated code runs in a separate, isolated Python process (`-I`) in a temporary directory, with a minimal environment, CPU and memory limits and a timeout. For production, use the bundled Docker profile with `--network none`
- **Pluggable LLM**: any OpenAI-compatible endpoint (`ML_LLM_BASE_URL`). Offline, the Developer uses a vetted template library of banking utilities (EMI, IBAN check, card masking, Luhn, CNIC formatting, compound interest), so the full pipeline runs end to end in tests and demos

### Java approval service
- **Separation of duties** per gate: the requester cannot approve, and only users with the right role can approve spec and release gates. Every decision is recorded

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/deliveries` | Python | Start a delivery from a feature request (runs until the first gate) |
| POST | `/v1/deliveries/{id}/approve` | Python | Approve the current gate and continue |
| GET | `/v1/deliveries/{id}` | Python | Full state: spec, design, code, tests, review, history |
| POST | `/api/v1/approvals` | Java | Record an approval with separation-of-duties checks |


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/feature-requests"] --> uc["Use case<br/>DeliveryService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | Spring AI version of the workflow for enterprise comparison<br/>Tool APIs the agents call (repo, tickets, CI) | LangGraph agents: PM, Architect, Developer, QA, Reviewer<br/>Feature request in; spec, code, tests and PR out |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** LangGraph, MCP (Model Context Protocol) tool servers, Spring AI, GitHub API, Docker sandbox, PostgreSQL (checkpoints), OpenTelemetry

**Design patterns:** State (graph state machine), Command (tools), Mediator (supervisor agent), Blackboard (shared memory), Human-in-the-Loop, Memento (checkpoints)

**System design:** Supervisor graph with bounded loops, retries and budgets; every step traced; humans approve the spec and the PR.

**Big data:** Not needed.

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-multi-agent-delivery.git && cd enterprise-ai-multi-agent-delivery

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn agentteam.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: Generated code runs only in an isolated, network-less sandbox; Tool allow-lists and least-privilege GitHub tokens; Defence against injection through repo content.
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card, roadmap
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
