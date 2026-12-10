# CodeVerity AI — engineering agent guide

Maintainer: Brajesh Kumar. Work in this repository without changing its identity or historical credits.

## Boundaries

- Keep default review mode deterministic and do not send code to a provider without operator enablement and consent.
- Maintain session isolation; do not persist submitted code, log secrets or bypass public-repository validation.
- Review schema changes across Python and TypeScript together.
- Treat triage and similarity as advisory. Keep all merge decisions with humans.
- Preserve original evaluation artifacts and external notices; never inflate performance statistics.
- Do not commit .env, provider credentials, generated stores, node_modules or build output.

## Verification

Run Python compilation, pytest, npm ci, npm run build and python scripts/check_docs.py. Run browser smoke checks where Chromium is available. Record actual outcomes in the pull request. Update documentation and tests for behavioral changes.

## Structure

api/ provides FastAPI and session handling; app/core/ contains the review engine; app/main.py is the Streamlit alternative; frontend/ is the React UI; eval/ and data/ contain evaluation material. Deployment uses Docker and Render. See docs/README.md.
