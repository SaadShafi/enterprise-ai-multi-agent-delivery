# Features and API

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
