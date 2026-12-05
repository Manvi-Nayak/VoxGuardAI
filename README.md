VoxGuard AI
Problem 4 --- AI Voice Agent Safety & Invariant Verification

VoxGuard AI is a transcript-based auditing prototype for autonomous
voice-agent conversations. It accepts call transcripts, evaluates them
against deterministic safety policies, stores structured findings, and
exposes evaluation status through an API.
Scope: The current prototype audits text transcripts. It assumes
speech-to-text is performed upstream. Raw-audio processing, speech
recognition, and live call intervention are not included.

What it does
- Accepts call metadata and ordered transcript turns through the
  call-ingestion API.
- Persists calls, transcript turns, and evaluation jobs.
- Evaluates transcripts using the policy registry and deterministic
  rule engine.
- Stores findings linked to their source call.
- Provides API routes for retrieving jobs and findings.
- Uses a job lifecycle to represent evaluation progress and outcomes.
The prototype is not a claim of production capacity for 100,000
calls/day. Capacity, latency, and concurrency guarantees must be
established with repeatable benchmarks on the submitted commit.
Architectural execution flow
Client / upstream voice platform
              |
              v
      POST /api/v1/calls
              |
              v
    Request/schema validation
              |
              v
   Persist call + transcript turns
              |
              v
      Create evaluation job
              |
              v
       Evaluation worker
              |
              v
    Policy registry / rule engine
              |
              v
       Structured findings
              |
              v
        Risk aggregation
              |
              v
    Persist result and job state
              |
              v
   Jobs / Findings API for review
Main code areas
  Path                                   Responsibility
  src/voxguard/main.py                 FastAPI application entry point

  src/voxguard/api/routes/             HTTP routes for calls, jobs, and
findings

  src/voxguard/schemas/                Request and response validation
models

  src/voxguard/database/               SQLAlchemy connection, models, and
repositories

  src/voxguard/engine/rule_engine.py   Deterministic policy-rule
evaluation

  src/voxguard/policies/registry.py    Policy definitions/registry

  src/voxguard/services/               Ingestion, evaluation worker, job
lifecycle, and risk scoring

  migrations/                          Alembic database migrations
tests/                               Unit and integration tests
Requirements
- Python 3.13 (the development environment used for this project)
- uv package manager
- Git
Dependencies should be installed from the committed lockfile. Commit
both pyproject.toml and uv.lock; use uv sync --locked so the
environment is not silently resolved to different dependency versions.
Setup
From the repository root:
uv sync --locked
Configure the database URL if needed. The current application defaults
to a local SQLite database:
$env:DATABASE_URL = "sqlite:///./data/voxguard.db"
Ensure the data/ directory exists before starting the application if
the configured SQLite database is stored there. Apply migrations if the
repository's Alembic configuration is present:
uv run alembic upgrade head
Run the API
From the repository root:
uv run uvicorn voxguard.main:app --app-dir src --host 127.0.0.1 --port 8000
Open the interactive API documentation at:
- http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
API workflow
1. Submit a call and transcript to POST /api/v1/calls.
2. Capture the returned call/job identifier.
3. Retrieve the job status using the jobs API.
4. Retrieve findings for the call using the findings API.
Use the request schemas and route definitions in src/voxguard/schemas/
and src/voxguard/api/routes/ as the source of truth for exact request
fields and response shapes.
Run tests
uv run pytest
Run a focused test module when debugging:
uv run pytest tests/unit/test_rule_engine.py -q
Reproducibility and verification
- uv.lock must be committed and kept in sync with pyproject.toml.
- Use uv sync --locked in clean environments and automated
  evaluation.
- Run the full test suite against the exact commit intended for
  submission.
- Include invariant tests for persistence consistency, valid job-state
  transitions, retry limits, finding-to-call linkage, and failure
  handling.
- Test adversarial and out-of-sample transcripts; do not rely only on
  the demonstration examples.
- Report measured p50/p95/p99 latency, throughput, queue delay, and
  error rate only after benchmarking the submitted commit on a
  documented environment.
One-command sample evaluation --- submission gate
The challenge requires one command that runs the complete solution on
bundled sample evaluation data in under three minutes. The current
repository tree available during README preparation contains the API and
evaluation worker, but does not show a confirmed sample-data runner or
bundled sample dataset. Therefore, the API startup command above is
not represented as satisfying this requirement.

Before submission, implement and test a repository-root demo command
(for example, uv run --locked python scripts/run_demo.py) that loads
bundled synthetic sample calls, runs the real ingestion and evaluation
path, and prints a concise summary of calls processed and findings
produced. Then replace this note with the exact verified command and
measured runtime. Do not commit a command that points to a script that
does not exist.
Current limitations
- Transcript-only evaluation; no audio/ASR pipeline.
- Deterministic rules can miss context-dependent violations and may
  require human review for ambiguous cases.
- SQLite is suitable for the prototype, not a demonstrated
  high-concurrency production queue.
- No production-scale throughput or latency claim is made without
  benchmark evidence.
- Any contextual LLM evaluation, external integrations, dashboard, or
  live intervention should be documented as implemented only after it
  is present and tested in the submitted code.
Project status
This repository is an engineering prototype under active development.
The submitted Git commit, tests, sample data, and benchmark evidence are
the authoritative description of what is implemented.