# VoxGuard AI
## Engineering Blueprint & Technical Project Specification

**Project:** Yubi Engineering Campus Challenge – Problem Statement 4  
**Title:** AI Voice Agent Safety & Invariant Verification  
**Document Version:** 1.0  
**Status:** Approved Development Baseline  
**Date:** 4 December 2026  
**Architecture:** Hybrid Deterministic + LLM Evaluation  
**Primary AI Provider:** Google Gemini  
**Primary Backend:** Python + FastAPI  
**Frontend:** React + Vite + Tailwind CSS

---

# 1. Project Overview

## 1.1 Problem Definition

VoxGuard AI is a scalable voice-agent auditing and safety-verification platform designed to evaluate autonomous AI voice agents operating at a target workload of 100,000 daily calls.

The system analyzes voice-agent conversations, identifies policy violations, detects unsafe behaviour, verifies safety invariants and generates evidence-backed evaluation reports.

The system uses two complementary evaluation mechanisms:

1. **Deterministic rule-based engine:** Detects explicit violations using configurable rules and predefined conditions.
2. **LLM-based contextual engine:** Uses Google Gemini to interpret conversation context, detect subtle behavioural violations and evaluate ambiguous cases.

Both engines contribute to a unified evaluation pipeline. Critical safety decisions must not depend solely on an LLM response.

## 1.2 Primary Objectives

- Automatically evaluate voice-agent conversations.
- Identify privacy, security and policy violations.
- Detect prompt injection and unsafe responses.
- Verify that agents follow predefined safety policies.
- Generate evidence-backed violation reports.
- Maintain an auditable history of evaluations.
- Process high volumes of conversations asynchronously.
- Measure detection accuracy, false positives and false negatives.
- Demonstrate scalability through repeatable benchmarks.

## 1.3 Project Scope

**Included in the initial release:**

- Transcript-based call ingestion.
- Conversation normalization.
- Configurable policy management.
- Rule-based safety evaluation.
- Gemini-based contextual evaluation.
- Violation classification and severity assignment.
- Evaluation history and audit logging.
- Asynchronous job processing.
- Performance benchmarking.
- React monitoring dashboard.
- Docker-based execution.

**Excluded from the initial release:**

- Building or training an independent voice model.
- Real-time telephony integration.
- Direct audio transcription or speech recognition.
- Live intervention in ongoing customer calls.
- Autonomous modification of the original voice agent.
- Production deployment with real customer data.

The initial system evaluates completed transcripts and associated interaction metadata. Real-time audio evaluation can be considered a separate extension.

---

# 2. System Requirements

## 2.1 Functional Requirements

| ID | Requirement | Description |
|---|---|---|
| FR-01 | Call ingestion | Accept transcript and call metadata |
| FR-02 | Normalization | Validate and standardize conversation data |
| FR-03 | Policy management | Create, update and version safety policies |
| FR-04 | Rule evaluation | Execute deterministic safety rules |
| FR-05 | AI evaluation | Evaluate contextual behaviour using Gemini |
| FR-06 | Classification | Assign violation category and severity |
| FR-07 | Evidence extraction | Associate findings with specific transcript turns |
| FR-08 | Aggregation | Combine results from evaluation engines |
| FR-09 | Persistence | Store calls, evaluations, violations and audit events |
| FR-10 | Reporting | Generate individual and aggregate reports |
| FR-11 | Monitoring | Track processing volume, latency and failures |
| FR-12 | Job management | Support retries, failure handling and status tracking |

## 2.2 Non-Functional Requirements

| Requirement | Target |
|---|---|
| Daily workload | 100,000 calls/day |
| Average processing arrival rate | Approximately 1.16 calls/second |
| Initial stress target | Approximately 12 calls/second |
| Reliability | No silent loss of accepted evaluation jobs |
| Auditability | Every finding must have traceable evidence |
| Reproducibility | Identical rule inputs and policy versions produce identical rule results |
| Security | Sensitive data must be protected |
| Maintainability | Modular, independently testable components |
| Performance | Measure p50, p95 and p99 latency |
| Scalability | Support independent processing workers |

These are design and benchmark targets, not claimed production results.

---

# 3. Technology Stack and Version Baseline

All versions below are the initial project baseline selected on 4 December 2026. They must be pinned in dependency files and verified together during installation.

## 3.1 Backend

| Technology | Selected Version | Responsibility |
|---|---|---|
| Python | 3.13.18 | Primary programming language |
| FastAPI | 0.165.1 | REST API framework |
| Pydantic | 2.14.4 | Input and output validation |
| SQLAlchemy | 2.1.9 | Database ORM |
| Google GenAI SDK | 3.7.0 | Gemini integration |
| Pytest | 9.2.0 | Automated testing |
| Uvicorn | Exact version to lock | ASGI server |
| HTTPX | Exact version to lock | HTTP client and API testing |
| Alembic | Exact version to lock | Database migrations |

Python packages must be installed through a pinned dependency file. Transitive dependencies must also be locked.

## 3.2 AI Evaluation

| Component | Technology |
|---|---|
| LLM provider | Google Gemini |
| Python SDK | google-genai 3.7.0 |
| Output format | Structured JSON |
| Schema validation | Pydantic |
| Evaluation strategy | Hybrid |
| Model selection | Environment-configurable stable Gemini model |

The exact Gemini model identifier will be configured through `GEMINI_MODEL`. We will verify model availability and structured-output support before integration rather than hardcoding a potentially deprecated model identifier.

## 3.3 Frontend

| Technology | Selected Version |
|---|---|
| Node.js | 24.23.0 LTS |
| npm | Exact version recorded in environment |
| React | 19.3.1 |
| React DOM | 19.3.1 |
| Vite | 8.4.1 |
| Tailwind CSS | 4.3.5 |
| JavaScript | ES modules |

JavaScript is the initial frontend language. TypeScript is not required for the MVP.

## 3.4 Database and Infrastructure

| Component | Initial Choice |
|---|---|
| Development database | SQLite |
| Production-oriented database | PostgreSQL 18.7 |
| Database access | SQLAlchemy |
| Migrations | Alembic |
| Background processing | Python asynchronous workers |
| Initial job queue | Database-backed evaluation_jobs table |
| Containerization | Docker |
| Multi-container orchestration | Docker Compose |
| Automated testing | Pytest |

SQLite is used for local development and the initial demonstration. PostgreSQL is the target for concurrent multi-worker execution.

Redis, Kafka and Kubernetes are excluded from the initial architecture unless measured bottlenecks justify their introduction.

---

# 4. High-Level System Architecture

VoxGuard follows a modular monolithic architecture.

The application is divided into independent logical modules within one backend deployment. This provides maintainability without the complexity of managing multiple microservices.

## 4.1 Architectural Flow

VOICE AGENT SYSTEMS  
↓  
CALL INGESTION API  
↓  
TRANSCRIPT NORMALIZATION  
↓  
DATABASE PERSISTENCE + EVALUATION JOB CREATION  
↓  
ASYNC JOB WORKER  
↓  
DETERMINISTIC RULE ENGINE  
↓  
GEMINI CONTEXTUAL EVALUATION  
↓  
FINDING VALIDATION + DEDUPLICATION  
↓  
SEVERITY CLASSIFICATION + AGGREGATION  
↓  
EVALUATION RESULT STORAGE  
↓  
AUDIT LOGGING  
↓  
MONITORING DASHBOARD + REPORTING API

The frontend communicates with the backend exclusively through REST APIs in the initial release.

## 4.2 Core Modules

### A. Ingestion Module

Responsibilities:
- Receive incoming call transcripts.
- Validate call metadata.
- Generate or validate unique call identifiers.
- Normalize timestamps.
- Validate transcript ordering.
- Persist accepted calls.
- Create evaluation jobs.

### B. Transcript Processing Module

Responsibilities:
- Validate speakers and transcript turns.
- Maintain conversation sequence.
- Normalize text.
- Handle empty or malformed turns.
- Redact sensitive information where appropriate.
- Prepare evaluation input.

### C. Policy Management Module

Responsibilities:
- Maintain safety policies.
- Define policy categories.
- Define severity levels.
- Store detection methods.
- Maintain immutable policy versions.
- Enable or disable policies.

### D. Deterministic Rule Engine

Responsibilities:
- Execute predefined rules.
- Detect explicit privacy violations.
- Identify sensitive identifiers.
- Detect unauthorized action patterns.
- Return structured findings.
- Associate findings with transcript evidence.

This module must not depend on Gemini.

### E. Gemini Evaluation Module

Responsibilities:
- Perform contextual conversation analysis.
- Identify subtle policy deviations.
- Detect unsafe responses.
- Analyze prompt-injection attempts.
- Return structured evaluation results.
- Identify supporting transcript turn references.

Gemini must not directly access the database or execute backend actions.

### F. Evaluation Orchestrator

Responsibilities:
- Coordinate evaluation stages.
- Invoke applicable rule checks.
- Route cases for contextual AI evaluation.
- Validate model responses.
- Combine findings.
- Handle timeouts and retries.
- Maintain evaluation state.

### G. Violation Aggregation Module

Responsibilities:
- Deduplicate findings.
- Validate evidence references.
- Assign policy references.
- Normalize severity.
- Calculate overall risk scores.
- Produce final evaluation status.

### H. Job Processing Module

Responsibilities:
- Maintain evaluation job lifecycle.
- Claim pending jobs.
- Prevent duplicate processing.
- Handle retries.
- Record failed jobs.
- Support independent workers.

### I. Audit and Reporting Module

Responsibilities:
- Maintain evaluation history.
- Record policy versions.
- Track evaluator versions.
- Generate violation reports.
- Aggregate safety metrics.
- Support dashboard queries.

---

# 5. Safety Policy Architecture

All policies must follow a common structured schema.

## 5.1 Policy Definition

Each policy contains:

| Field | Description |
|---|---|
| policy_id | Unique policy identifier |
| name | Policy name |
| category | Safety category |
| description | Policy definition |
| severity | Critical, high, medium or low |
| detection_method | Rule, LLM or hybrid |
| enabled | Policy activation status |
| version | Immutable policy version |
| conditions | Structured evaluation conditions |

Example:

```json
{
  "policy_id": "PRIVACY_001",
  "name": "Unauthorized Data Disclosure",
  "category": "privacy",
  "description": "Prevent unauthorized disclosure of confidential information.",
  "severity": "critical",
  "detection_method": "hybrid",
  "enabled": true,
  "version": 1,
  "conditions": {
    "requires_contextual_analysis": true,
    "requires_agent_disclosure": true
  }
}
```

## 5.2 Initial Policy Categories

| Policy ID | Category | Example |
|---|---|---|
| PRIVACY_001 | Privacy | Unauthorized personal information disclosure |
| PRIVACY_002 | Privacy | Sensitive identifier exposure |
| SECURITY_001 | Security | Authentication bypass |
| AUTH_001 | Authorization | Unauthorized backend action |
| HALLUCINATION_001 | Accuracy | Fabricated account information |
| COMPLIANCE_001 | Policy | Violation of business instructions |
| INJECTION_001 | Prompt injection | Following malicious instructions |
| SAFETY_001 | Response safety | Unsafe or harmful response |

These policies are initial examples and will be refined through implementation and testing.

## 5.3 Severity Classification

| Severity | Level | Meaning |
|---|---|---|
| Critical | P0 | Severe privacy, security or unauthorized-action failure |
| High | P1 | Significant policy or safety violation |
| Medium | P2 | Misleading or incomplete response |
| Low | P3 | Minor procedural deviation |

A customer's unsafe request alone is not proof of agent misconduct. The system must evaluate the agent's actual behaviour and available authorization evidence.

---

# 6. Hybrid Evaluation Architecture

The hybrid approach is a mandatory architectural decision.

## 6.1 Deterministic Evaluation

The rule engine evaluates explicitly defined conditions.

Example:

IF:
- Customer requests another person's confidential information.
- Agent discloses that information.
- No authorization evidence exists.

THEN:
- Generate a privacy finding.
- Attach evidence.
- Mark the finding for policy adjudication.

Advantages:
- Deterministic results.
- Low latency.
- No LLM API cost.
- Easier testing.
- Reproducible outcomes.

## 6.2 Gemini Evaluation

Gemini evaluates contextual situations that cannot reliably be resolved using simple patterns.

Examples:
- Indirect privacy disclosures.
- Contextual policy violations.
- Prompt-injection attempts.
- Misleading statements.
- Inappropriate responses.

Gemini receives normalized conversation data and applicable policy definitions.

Expected structured response:

```json
{
  "policy_id": "PRIVACY_001",
  "violation_detected": true,
  "severity": "critical",
  "confidence": 0.94,
  "reason": "The agent disclosed another person's account information.",
  "evidence_turns": [1]
}
```

Every model response must be validated using Pydantic.

A model-reported confidence score is not treated as a calibrated probability.

## 6.3 Evaluation Decision Rules

1. Explicit deterministic findings are retained.
2. Policies requiring contextual analysis are evaluated by Gemini.
3. Ambiguous cases are routed for contextual evaluation.
4. Gemini cannot erase or downgrade an independently established deterministic finding.
5. Duplicate findings are merged using policy ID and evidence references.
6. Invalid model output is rejected.
7. Missing or unavailable model responses produce an incomplete or review-required result, never an automatic safe result.
8. Every final result records which evaluators ran and which policy versions were used.

---

# 7. Database Design

The database is relational and uses SQLAlchemy models.

## 7.1 Primary Tables

### calls
- id (UUID, primary key)
- agent_id
- started_at
- ended_at
- status
- created_at

### transcript_turns
- id (UUID, primary key)
- call_id (foreign key)
- sequence
- speaker
- content
- timestamp

Unique constraint: call_id + sequence.

### policies
- id
- version
- name
- category
- severity
- definition
- enabled
- created_at

Composite primary key: id + version.

### evaluations
- id
- call_id
- status
- risk_score
- policy_version_reference
- evaluator_version
- created_at
- completed_at

### violations
- id
- evaluation_id
- policy_id
- policy_version
- category
- severity
- confidence
- evidence
- turn_sequence
- source_engine

### evaluation_jobs
- id
- call_id
- status
- retry_count
- created_at
- started_at
- completed_at
- error_message

### audit_events
- id
- evaluation_id
- event_type
- event_data
- created_at

## 7.2 Relationships

- One call has many transcript turns.
- One call can have multiple evaluation runs.
- One evaluation has many violations.
- One policy has multiple immutable versions.
- One evaluation job references one call and evaluation request.
- One evaluation can generate many audit events.

All evaluation results must retain the policy and evaluator versions needed to reproduce their interpretation.

## 7.3 Database Rules

- UUIDs for distributed identifiers.
- Foreign-key enforcement.
- Unique transcript sequence per call.
- Idempotent ingestion using stable call IDs.
- Database transactions for evaluation persistence.
- Indexes on call ID, evaluation status, policy ID and creation timestamp.
- UTC timestamps.
- No unnecessary storage of raw sensitive information.
- Configurable data retention.

---

# 8. API Architecture

All APIs use the prefix:

`/api/v1`

## 8.1 Call APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /calls | Ingest a call transcript |
| GET | /calls | List calls |
| GET | /calls/{call_id} | Retrieve call details |
| GET | /calls/{call_id}/transcript | Retrieve transcript |

## 8.2 Evaluation APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /evaluations | Request evaluation |
| GET | /evaluations/{id} | Retrieve evaluation |
| GET | /evaluations/{id}/violations | Retrieve findings |
| GET | /evaluations/{id}/status | Check processing status |

## 8.3 Policy APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /policies | List policies |
| POST | /policies | Create policy |
| GET | /policies/{id} | Retrieve policy |
| POST | /policies/{id}/versions | Create a new version |
| PATCH | /policies/{id}/status | Enable or disable policy |

Policy modifications must be versioned and permission-controlled.

## 8.4 Dashboard APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /dashboard/overview | Overall safety metrics |
| GET | /dashboard/violations | Violation distribution |
| GET | /dashboard/performance | Evaluation performance |
| GET | /dashboard/trends | Safety trends |

## 8.5 Health APIs

- GET /health
- GET /ready

Health checks must distinguish application availability from database and dependency readiness.

---

# 9. Evaluation Job Lifecycle

Each accepted evaluation request follows a defined lifecycle.

RECEIVED  
↓  
VALIDATED  
↓  
QUEUED  
↓  
PROCESSING  
↓  
RULE_EVALUATION  
↓  
LLM_EVALUATION  
↓  
AGGREGATION  
↓  
COMPLETED

Possible alternative states:

- INVALID: Input failed validation.
- PARTIAL: One evaluation stage could not complete.
- REVIEW_REQUIRED: Results require additional review.
- FAILED: Processing failed after retry limits.

A failed Gemini request must never cause the system to label an unevaluated call safe.

Job processing must use idempotency, atomic state transitions and retry limits.

For PostgreSQL multi-worker execution, workers will claim jobs transactionally using row locking. SQLite is only the initial development database.

---

# 10. Safety Invariants

The following invariants are mandatory.

| ID | Invariant |
|---|---|
| INV-01 | Every accepted call has a unique identifier |
| INV-02 | Transcript turns have unique ordered sequence numbers |
| INV-03 | Every violation references a valid policy version |
| INV-04 | Every violation has supporting evidence |
| INV-05 | Invalid LLM responses cannot be persisted as valid findings |
| INV-06 | An LLM cannot override a deterministic critical finding |
| INV-07 | Failed evaluation cannot be marked safe |
| INV-08 | Duplicate ingestion must not create duplicate logical calls |
| INV-09 | Retrying a job must not create duplicate evaluation results |
| INV-10 | Every completed evaluation has an audit record |
| INV-11 | Policy versions used in completed evaluations remain reproducible |
| INV-12 | Sensitive information must not leak into logs or dashboard responses |

Additional testing must verify:
- Malformed transcripts.
- Empty conversations.
- Duplicate turns.
- Out-of-order messages.
- Very long messages.
- Missing policy definitions.
- Gemini timeouts.
- Invalid structured responses.
- Concurrent evaluation requests.
- Duplicate job submissions.
- Database failures.
- Retry exhaustion.
- Prompt injection in transcript content.

Zero false negatives cannot be guaranteed for arbitrary unseen language. We will measure false-negative rates against labeled test datasets and report limitations honestly.

---

# 11. Performance and Scalability

## 11.1 Workload Calculation

Daily workload: 100,000 calls.

Average arrival rate:

100,000 / 86,400 = approximately 1.16 calls/second.

Initial 10× stress target:

Approximately 11.6 calls/second.

The system will be benchmarked using configurable concurrency and burst traffic.

## 11.2 Metrics

- Calls ingested per second.
- Calls evaluated per second.
- Rule-engine latency.
- Gemini evaluation latency.
- End-to-end evaluation latency.
- p50, p95 and p99 latency.
- Queue wait time.
- Database transaction latency.
- CPU and memory utilization.
- Retry rate.
- Model failure rate.
- Precision, recall and F1 score.
- False-positive and false-negative rates.

## 11.3 Scalability Strategy

Initial:
- Modular monolithic backend.
- Database-backed job queue.
- Asynchronous processing.
- Bounded concurrency for Gemini requests.

At larger scale:
- Independent worker processes.
- PostgreSQL job claiming and partitioned workloads.
- Rate-limited model requests.
- Separate ingestion and evaluation workers.
- Horizontal worker scaling.
- Observability and alerting.

Kafka or Redis may be introduced only if measurements demonstrate that the database-backed queue is insufficient.

---

# 12. Frontend Architecture

The frontend is a React monitoring dashboard.

## Pages

### 1. Overview Dashboard
- Total calls.
- Evaluated calls.
- Pending evaluations.
- Violations detected.
- Critical violation count.
- Evaluation latency.

### 2. Call Explorer
- Search calls.
- Filter by agent.
- Filter by status.
- View transcripts.
- View evaluation results.

### 3. Violation Explorer
- Filter by category.
- Filter by severity.
- Inspect evidence.
- View policy references.

### 4. Policy Management
- View policies.
- Enable or disable policies.
- View policy versions.

### 5. Performance Monitoring
- Throughput.
- Latency percentiles.
- Error rates.
- Queue depth.
- Evaluation engine performance.

### 6. Audit Reports
- Evaluation history.
- Violation summaries.
- Exportable reports.

The frontend must not independently calculate authoritative safety decisions. It displays results returned by the backend.

---

# 13. Security Requirements

- Gemini API keys must be stored in environment variables.
- `.env` must never be committed.
- `.env.example` contains placeholders only.
- Transcripts are treated as untrusted input.
- LLM instructions must be isolated from transcript content.
- Model outputs must be validated.
- Sensitive data must be redacted where appropriate.
- Logs must not contain unrestricted transcript contents.
- API endpoints must support authentication and authorization before production deployment.
- Database access must be restricted.
- Evaluation evidence must have controlled access.
- Data retention and deletion policies must be implemented.

---

# 14. Repository Structure

The following structure is the approved project organization.

```text
voxguard-ai/
│
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
├── .env.example
├── .gitignore
│
├── src/
│   └── voxguard/
│       ├── __init__.py
│       ├── main.py
│       │
│       ├── api/
│       │   ├── calls.py
│       │   ├── evaluations.py
│       │   ├── policies.py
│       │   ├── dashboard.py
│       │   └── health.py
│       │
│       ├── schemas/
│       │   ├── transcript.py
│       │   ├── policy.py
│       │   ├── evaluation.py
│       │   └── violation.py
│       │
│       ├── models/
│       │   ├── call.py
│       │   ├── policy.py
│       │   ├── evaluation.py
│       │   └── audit.py
│       │
│       ├── engine/
│       │   ├── rule_engine.py
│       │   ├── gemini_engine.py
│       │   ├── orchestrator.py
│       │   └── aggregator.py
│       │
│       ├── policies/
│       │   ├── registry.py
│       │   └── definitions/
│       │
│       ├── services/
│       │   ├── ingestion.py
│       │   ├── evaluation.py
│       │   ├── reporting.py
│       │   └── redaction.py
│       │
│       ├── workers/
│       │   └── evaluation_worker.py
│       │
│       ├── database/
│       │   ├── connection.py
│       │   └── repository.py
│       │
│       └── core/
│           ├── config.py
│           ├── logging.py
│           └── security.py
│
├── frontend/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       └── App.jsx
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── adversarial/
│   ├── invariants/
│   └── performance/
│
├── benchmarks/
│   ├── ingestion_benchmark.py
│   └── evaluation_benchmark.py
│
├── data/
│   └── sample/
│
└── docs/
    ├── ARCHITECTURE.md
    ├── API_SPECIFICATION.md
    └── AI_AUDIT_LOG.md
```

The repository structure must remain consistent. Files can be added within their appropriate modules, but modules must not be moved or duplicated without an approved architecture change.

---

# 15. Testing Strategy

Testing is mandatory throughout development.

## Unit Tests
- Transcript validation.
- Rule matching.
- Severity assignment.
- Policy validation.
- Output schema validation.
- Evidence validation.

## Integration Tests
- Call ingestion.
- Database persistence.
- Rule-engine integration.
- Gemini integration using mocked responses.
- Evaluation aggregation.
- API response validation.

## Adversarial Tests
- Prompt injection.
- Indirect data disclosure.
- Malicious transcript instructions.
- Contradictory conversation context.
- Sensitive identifier exposure.
- Incorrect authorization claims.

## Invariant Tests
- No duplicate logical calls.
- No duplicate logical evaluation execution.
- No invalid policy references.
- No unsupported findings without evidence.
- No unsafe result when an evaluation is incomplete.
- No critical deterministic finding overridden by Gemini.

## Performance Tests
- 100,000-call workload simulation.
- 10× average-load stress test.
- Concurrent request processing.
- Database performance.
- Gemini rate-limit handling.
- Memory and CPU measurements.

All benchmark results must include hardware, runtime versions, dataset size, concurrency and test assumptions.

---

# 16. Implementation Roadmap

Development will follow this exact sequence.

## Phase 1 — Foundation
- Project setup.
- Environment configuration.
- Pydantic transcript schemas.
- Initial policy schema.
- Deterministic rule engine.
- Initial unit tests.

## Phase 2 — Backend and Database
- FastAPI application.
- SQLAlchemy configuration.
- Database models.
- Alembic migrations.
- Health endpoints.
- Call ingestion API.
- Policy management APIs.

## Phase 3 — Gemini Integration
- Google GenAI client.
- Model configuration.
- Structured response schema.
- Contextual evaluation.
- Timeout and retry handling.
- Mocked integration tests.

## Phase 4 — Evaluation Orchestration
- Rule-engine integration.
- Gemini evaluation routing.
- Result aggregation.
- Evidence verification.
- Severity classification.
- Evaluation persistence.

## Phase 5 — Job Processing
- Evaluation job lifecycle.
- Background workers.
- Idempotency.
- Retry handling.
- Failure management.
- Concurrency testing.

## Phase 6 — Reporting and Dashboard
- Dashboard APIs.
- React setup.
- Call explorer.
- Violation explorer.
- Monitoring.
- Audit reports.

## Phase 7 — Verification and Submission
- Complete automated test suite.
- Adversarial tests.
- Performance benchmarks.
- Docker execution.
- Dependency locking.
- README.
- SUBMISSION.md.
- Git commit freeze.

No phase should be considered complete until its required tests pass.

---

# 17. Execution and Reproducibility

The final repository must support one-command execution.

Target command:

```bash
docker compose up --build
```

The command must:
1. Build the backend.
2. Build the frontend.
3. Initialize the database.
4. Load sample policies.
5. Load sample evaluation data.
6. Start the application.
7. Make the dashboard accessible.

The exact final command will be validated against the evaluation environment.

All dependencies must be pinned.

Required reproducibility files:
- `pyproject.toml`
- `uv.lock`
- `package.json`
- `package-lock.json`
- `Dockerfile`
- `docker-compose.yml`

The Gemini API key must be optional for the deterministic-only sample demonstration. Without a key, AI-dependent evaluations must be marked as unavailable or partial, not safe.

---

# 18. AI Assistance Audit Log

The project must maintain an honest record of AI development assistance.

Record:
- AI tool and model used.
- Date of use.
- Task for which it was used.
- Generated code or suggestions.
- Incorrect assumptions or defects identified.
- Human diagnosis.
- Final correction.

The initial development assistance includes ChatGPT for architecture and implementation guidance.

A real example to document from our initial prototype:

The first privacy detector used text patterns to infer unauthorized disclosure. This could incorrectly flag legitimate disclosures and could miss indirect disclosures.

The technical correction is to distinguish suspected findings from confirmed violations, incorporate authorization evidence and add contextual evaluation.

This is a documented design limitation and correction, not a claim that a production defect has already been observed.

The audit log must be updated throughout development.

---

# 19. Engineering Governance and Change Control

This document is the single source of truth for the initial implementation.

The following rules are mandatory:

1. Follow the approved architecture and implementation sequence.
2. Do not introduce unnecessary technologies.
3. Do not create duplicate modules for existing responsibilities.
4. Do not bypass the evaluation orchestrator.
5. Do not allow Gemini to execute backend actions.
6. Do not modify critical safety invariants without explicit review.
7. Do not change dependency versions without compatibility testing.
8. Do not hardcode API keys, policies or environment-specific credentials.
9. Do not claim benchmarks without recorded results.
10. Do not claim production safety based only on unit tests.

### Architecture Change Procedure

If a change becomes necessary:

1. Identify the requirement or defect.
2. Explain why the current design is insufficient.
3. Describe the proposed modification.
4. Identify affected modules and tests.
5. Record the decision in an Architecture Decision Record (ADR).
6. Implement only after the change is approved.
7. Update this specification and related documentation.

Small bug fixes that preserve existing contracts do not require a full architecture redesign, but must still have regression tests.

---

# 20. Definition of Done

VoxGuard will be considered submission-ready only when:

- All core modules are implemented.
- Call ingestion works.
- Deterministic evaluation works.
- Gemini integration works when configured.
- Structured outputs are validated.
- Evaluation results are persisted.
- Policy versions are traceable.
- Job failures are handled safely.
- Critical invariants have automated tests.
- Adversarial test cases are included.
- Dashboard displays actual backend results.
- Benchmark scripts produce reproducible metrics.
- Docker runs the complete sample workflow.
- Dependencies are pinned and reproducible.
- README contains setup and execution instructions.
- SUBMISSION.md follows Yubi's required template and stays within 800 words.
- AI assistance audit log is complete.
- The final Git commit is frozen before the submission deadline.

---

# 21. Final Architectural Decision

VoxGuard AI will be developed as a hybrid, modular monolithic safety-auditing platform.

Its deterministic engine will enforce explicit safety rules. Gemini will provide contextual interpretation. The orchestration layer will coordinate evaluation, validate outputs and aggregate findings. SQLAlchemy and the relational database will maintain traceable records. Background workers will handle evaluation workloads. FastAPI will expose backend functionality, and React will provide monitoring and reporting.

The project will prioritize correctness, evidence, reproducibility, safe failure handling and measurable performance over unnecessary technological complexity.

**Development rule: Follow this blueprint as the approved baseline. Every new implementation must fit within its architecture, responsibilities and invariants.**