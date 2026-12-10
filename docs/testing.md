# Verification plan

The local hardened adaptation reported 56 passing Python tests (44 baseline and 12 regression cases). The public repository does not yet contain the test suite or application. Do not describe the local result as a public CI run.

| Area | Required verification before release |
| --- | --- |
| API | Session isolation, scoped reset, body size limits, origin checks |
| Review | Schema validation, valid diff locations, mock fallback |
| Similarity | Known synthetic positive and negative examples; no automatic misconduct claims |
| Frontend | Dependency installation, typecheck and build, navigation, mobile layout and keyboard use |
| Hosting | Health endpoint, HTTPS cookies, privacy defaults, resource limits |

Use synthetic fixtures and keep external model calls opt-in. Record the commit and environment for each run. Frontend build and browser evidence are not yet available.
