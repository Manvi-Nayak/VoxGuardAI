Problem 4 --- AI Voice Agent Safety & Invariant Verification

Candidate Name: Manvi Nayak

Institution & Roll Identifier: VIT Bhopal University |
[23BCE11635]

GitHub Repository Link: [https://github.com/Manvi-Nayak/VoxGuardAI]

Target Commit Hash: [8c322532f2b3990614702c3d29ef008f37d0c108]

1. Problem Definition
Autonomous voice agents handle large volumes of conversations, creating
privacy, compliance, and trust risks when they produce unsafe responses
or violate policy. VoxGuard AI aims to audit conversations against
explicit safety policies, preserve evidence, and make failed or
uncertain evaluations visible instead of silently treating them as safe.

The current prototype audits transcripts. Speech-to-text is assumed
to happen upstream; raw-audio processing, speech recognition, and live
intervention are outside the current scope.
2. Solution Approach with Use Case
1. An operator or integrated service submits call metadata and
   transcript turns through the call-ingestion API.
2. The API validates and stores the call and turns, then creates an
   evaluation job.
3. The evaluation workflow applies deterministic policy rules to the
   transcript.
4. Detected issues are stored as structured findings and contribute to
   a call-level risk/severity result.
5. The operator retrieves job status and findings through the API for
   review.
Trade-offs: Deterministic rules are explainable, testable, and
predictable, making them a useful baseline. They can miss
context-dependent violations or flag ambiguous language, so uncertain
findings need review. Transcript-first auditing keeps the prototype
focused, but cannot detect information lost during transcription or
audio-specific issues.
3. User Interface Design
The current deliverable is API/backend-first; a dedicated operator
dashboard is not part of the verified implementation. The API supports
call submission and retrieval of evaluation jobs and findings. A future
dashboard could display status, severity, evidence, and review state.
4. System Architecture & Technical Approach
The application uses FastAPI routes, Pydantic schemas, SQLAlchemy
persistence, evaluation services, a policy registry, and a deterministic
rule engine. Alembic manages database migrations; SQLite is used in the
prototype.

A call consists of metadata and ordered transcript turns. Ingestion
stores the call, turns, and queued job. The evaluator applies policy
predicates and emits structured findings, which are persisted and linked
to the call. Risk scoring aggregates finding severity into a call-level
result.

Formally, for call (c), evaluate transcript (T_c) against policy set (P)
to produce (F_c = {f \mid {=tex}f \text{ is triggered by }{=tex}
(T_c,P)}). The call-level risk result is derived from (F_c). Python,
FastAPI, SQLAlchemy, and Alembic provide a modular service, persistence,
and schema-versioning foundation. The current prototype uses
deterministic rules; it does not claim an implemented LLM safety
evaluator.
5. Invariants, Concurrency & Edge Conditions
- Call, transcript turns, and the associated evaluation job must be
  persisted consistently.
- Every finding must remain linked to its source call and be
  retrievable for audit.
- Job transitions must follow the defined lifecycle; failed or
  incomplete evaluation must not be represented as safe.
- Retry limits must be respected.
- Duplicate processing and concurrent-worker guarantees must be
  established by explicit tests before being claimed as
  production-ready.
Existing tests cover database models and repositories, call ingestion,
transcript handling, policy/rule evaluation, job lifecycle, and
health/API behavior. Adversarial and high-contention coverage should be
expanded and reported with test evidence.
6. Empirical Benchmarks & Performance Metrics
No validated throughput or latency benchmark is claimed yet. 100,000
calls/day is approximately 1.16 calls/second on average; 10× that
average is approximately 11.6 calls/second. These are workload
calculations, not measured capacity.

A benchmark should record hardware/OS, Python and locked dependency
versions, database configuration, transcript size, and concurrency.
Report throughput, p50/p95/p99 ingestion and evaluation latency, queue
delay, and error rate. Add results only after running against the
submitted commit.
7. Trade-Off Analysis & Scalability Limits
SQLite simplifies local development but may become a write-contention
and multi-worker bottleneck. At 10× load, measure database writes, job
claiming, and rule-evaluation throughput. A production evolution could
use PostgreSQL with safe concurrent job claiming (such as row locking
with SKIP LOCKED), and scale stateless API and worker processes
independently. Batching and queue partitioning should follow measured
need. These are proposed improvements, not current capabilities.
8. AI Assistance Audit Log (Mandatory)
Tools used: ChatGPT supported architecture discussions,
implementation guidance, debugging, and drafting. VS Code was used for
development. Add any other AI coding tools actually used.

Flawed AI-generated assumption: An AI suggestion placed the
job-attempt increment in both the atomic claim operation and the
lifecycle transition to PROCESSING. If both execute, one attempt is
counted twice and retry limits may be reached prematurely. The invariant
is that exactly one component owns the increment. Verify the final code
and tests reflect this diagnosis; revise this example if the submitted
implementation differs.
