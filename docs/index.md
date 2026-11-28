# Multi-Agent Software Delivery Team

**Project 15 of 16 in [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab)** - Agentic AI - lead language: **Python**

PM, Architect, Developer, QA and Reviewer agents that turn a feature request into a spec, code, tests and a pull request, with human approval gates.

## What you will build

**Java**

- Spring AI version of the workflow for enterprise comparison
- Tool APIs the agents call (repo, tickets, CI)

**Python**

- LangGraph agents: PM, Architect, Developer, QA, Reviewer
- Feature request in; spec, code, tests and PR out

## Architecture at a glance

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

Start with the [tutorial](tutorial/01-setup.md).
