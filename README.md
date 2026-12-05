VoxGuard AI
Problem 4 --- AI Voice Agent Safety & Invariant Verification

VoxGuard AI is a transcript-based auditing prototype for autonomous
voice-agent conversations. It accepts call transcripts, evaluates them
against deterministic safety policies, stores structured findings, and
exposes evaluation status through an API.
Current scope: The prototype audits text transcripts and assumes
speech-to-text is performed upstream. Raw-audio processing, speech
recognition, and live call intervention are not included.

Table of Contents
- Overview
- What It Does
- Architecture
- Project Structure
- Requirements
- Setup
- Run the API
- API Workflow
- Run Tests
- Reproducibility and
  Verification
- One-Command Sample Evaluation
- Current Limitations
- Project Status
Overview
Autonomous voice agents can process large volumes of conversations.
VoxGuard AI provides a structured way to inspect those conversations for
policy violations, record findings, and expose evaluation progress for
review.

The current prototype is API/backend-first. It is not a claim of
production capacity for 100,000 calls per day. Capacity, latency, and
concurrency guarantees must be established through repeatable benchmarks
against the submitted commit.
What It Does
- Accepts call metadata and ordered transcript turns through the
  call-ingestion API.
- Persists calls, transcript turns, and evaluation jobs.
- Evaluates transcripts using a policy registry and deterministic rule
  engine.
- Stores findings linked to their source calls.
- Provides API routes for retrieving jobs and findings.
- Uses a job lifecycle to represent evaluation progress and outcomes.
Architecture
Architectural Execution Flow
Client / Upstream Voice Platform
              |
              v
       POST /api/v1/calls
              |
              v
     Request / Schema Validation
              |
              v
   Persist Call + Transcript Turns
              |
              v
       Create Evaluation Job
              |
              v
        Evaluation Worker
              |
              v
    Policy Registry / Rule Engine
              |
              v
       Generate Structured Findings
              |
              v
         Risk Aggregation
              |
              v
    Persist Findings + Job State
              |
              v
     Jobs / Findings API for Review
Execution Stages
1. Ingestion: A client or upstream voice platform submits call
   metadata and transcript turns.
2. Validation: The API validates the request against the
   application schemas.
3. Persistence: The call and transcript turns are stored, and an
   evaluation job is created.
4. Evaluation: The evaluation worker processes the job using the
   policy registry and deterministic rule engine.
5. Finding generation: Detected policy issues are represented as
   structured findings linked to the call.
6. Risk aggregation: Finding severity is aggregated into a
   call-level risk result.
7. Retrieval: Operators or integrated services retrieve job status
   and findings through the API.
Project Structure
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

  src/voxguard/policies/registry.py    Policy definitions and registry

  src/voxguard/services/               Ingestion, evaluation worker, job
lifecycle, and risk scoring

  migrations/                          Alembic database migrations
tests/                               Unit and integration tests
Requirements
- Python 3.13 (development environment used for this project)
- uv package manager
- Git
Dependency Reproducibility
The repository should include both pyproject.toml and uv.lock.
Install dependencies with uv sync --locked so the environment uses the
committed lockfile rather than silently resolving newer dependency
versions.
Setup
Run these commands from the repository root.
1. Install locked dependencies
uv sync --locked
2. Configure the database
The current application defaults to a local SQLite database. To set it
explicitly in PowerShell:
$env:DATABASE_URL = "sqlite:///./data/voxguard.db"
Ensure the data/ directory exists before starting the application if
the configured SQLite database is stored there.
3. Apply database migrations
If the repository's Alembic configuration is present:
uv run alembic upgrade head
Run the API
Start the FastAPI application from the repository root:
uv run uvicorn voxguard.main:app --app-dir src --host 127.0.0.1 --port 8000
Once the server is running, open:
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
API Workflow
1. Submit a call and its transcript to POST /api/v1/calls.
2. Capture the returned call or evaluation-job identifier.
3. Retrieve the evaluation job status using the jobs API.
4. Retrieve findings for the call using the findings API.
For exact request fields and response formats, refer to the source of
truth in:
- src/voxguard/schemas/
- src/voxguard/api/routes/
Run Tests
Run the complete test suite:
uv run pytest
Run an individual test module while debugging:
uv run pytest tests/unit/test_rule_engine.py -q
Reproducibility and Verification
Before submitting or evaluating a commit:
- Keep uv.lock committed and synchronized with pyproject.toml.
- Use uv sync --locked in clean environments and automated
  evaluation.
- Run the full test suite against the exact commit intended for
  submission.
- Include invariant tests for persistence consistency, valid job-state
  transitions, retry limits, finding-to-call linkage, and failure
  handling.
- Test adversarial and out-of-sample transcripts; do not rely only on
  demonstration examples.
- Report measured p50/p95/p99 latency, throughput, queue delay, and
  error rate only after benchmarking the submitted commit in a
  documented environment.
One-Command Sample Evaluation
Submission requirement: The challenge requires one command that
runs the complete solution against bundled sample evaluation data in
under three minutes.

The repository tree inspected while preparing this README showed the API
and evaluation worker, but did not confirm a sample-data runner or
bundled sample dataset. Therefore, the API startup command in this
README is not claimed to satisfy the one-command sample-evaluation
requirement.

Before submission, implement and test a repository-root demo command
(for example, uv run --locked python scripts/run_demo.py) that:
1. Loads bundled synthetic sample calls.
2. Runs those calls through the real ingestion and evaluation path.
3. Prints a concise summary of calls processed and findings produced.
4. Completes within the required three-minute limit.
After the runner and sample data exist and have been tested, replace
this section with the exact verified command and measured runtime. Do
not document or submit a command that points to a script that does not
exist.
Current Limitations
- Transcript-only evaluation: There is no raw-audio or ASR
  pipeline.
- Rule-based evaluation: Deterministic rules can miss
  context-dependent violations and may require human review for
  ambiguous cases.
- Database scale: SQLite is used for the prototype;
  high-concurrency production behavior has not been demonstrated.
- Performance evidence: No production-scale throughput or latency
  claim is made without benchmark evidence.
- Unverified extensions: Contextual LLM evaluation, external
  integrations, a dashboard, and live intervention should be described
  as implemented only after they exist in the code and have been
  tested.
Project Status
VoxGuard AI is an engineering prototype under development. The submitted
Git commit, its tests, bundled sample data, and benchmark evidence are
the authoritative record of what is implemented and verified.
