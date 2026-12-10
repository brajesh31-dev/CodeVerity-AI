# API reference

Interactive schema: http://localhost:8000/docs when the backend is running. All routes below are relative to the same origin. Use a cookie-preserving client for session-local operations.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/health | Backend and provider mode |
| GET | /api/samples | Bundled sample metadata |
| GET | /api/samples/{sample_id} | Sample details and diff |
| POST | /api/review | Analyze a sample, public PR or pasted diff |
| GET | /api/reviews/{sub_id} | Retrieve a review within the current session |
| GET | /api/queue | Priority-sorted session queue; optional triage filter |
| GET | /api/stats | Session aggregate statistics |
| POST | /api/reset | Reset only the caller's active session |

Review requests accept a public PR URL, pasted diff or bundled sample identifier with track and week metadata. Consult OpenAPI for current schema and allowed values. Live inference requires both server configuration and explicit consent. Invalid input can return 422; rejected cross-site writes return 403, oversize bodies return 413 and rate limits return 429. Do not treat automated comments as confirmed defects.

~~~bash
curl -fsS http://localhost:8000/api/health
curl -fsS http://localhost:8000/api/samples
~~~
