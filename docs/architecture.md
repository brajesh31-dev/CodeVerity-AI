# Architecture

CodeVerity AI combines a React SPA and FastAPI, with an optional Streamlit UI sharing the same review engine.

~~~mermaid
flowchart LR
    A[Public PR or pasted diff] --> B[API boundary]
    B --> C[Diff parser]
    C --> D[Static checks]
    C --> E[Similarity]
    C --> F[Mock or consented model]
    D --> G[Priority and triage]
    E --> G
    F --> G
    G --> H[Session-local results]
    H --> I[Human reviewer]
~~~

## Components and data flow

| Module | Responsibility |
| --- | --- |
| api/server.py | HTTP validation, request bounds, API routes and SPA serving |
| api/session.py | Anonymous cookie sessions and bounded stores |
| app/core/github.py | Public PR metadata and diff retrieval |
| app/core/diff_parser.py | Files, hunks and line locations |
| app/core/static_checks.py | Deterministic issue heuristics |
| app/core/similarity.py | Normalized text similarity |
| app/core/llm_reviewer.py | Structured rubric, provider fallback and comment validation |
| app/core/triage.py | Priority and safety rails |
| app/core/pipeline.py | Review orchestration and store |

Data from PRs and diffs is untrusted. The API checks size and origins, providers require consent, and comment locations are validated against parsed diffs. Reviews remain session-scoped in memory. Model output is advisory and not authoritative. Horizontal scaling, account authentication and durable storage are future work.
