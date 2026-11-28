# Next steps: Multi-Agent Software Delivery Team

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (SWE-bench Lite style tasks, synthetic feature requests) and publish metrics in the model card
- [ ] Target architecture at scale: Supervisor graph with bounded loops, retries and budgets; every step traced; humans approve the spec and the PR.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- LangGraph
- MCP (Model Context Protocol) tool servers
- Spring AI
- GitHub API
- Docker sandbox
- PostgreSQL (checkpoints)
- OpenTelemetry
