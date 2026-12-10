# Testing and verification

The local hardened application passed 56 Python tests, including 12 regression cases. Run the repository checks and consult GitHub Actions before deploying.

~~~bash
python -m compileall -q api app data eval tests
python -m pytest -q
cd frontend
npm ci
npm run build
~~~

Test API session isolation, reset scope, request limits, origin checks, diff parsing, static analysis, similarity, model schema and fallback. Frontend browser verification remains separate from the build. Mock mode is the default. Live evaluation consumes quota and requires explicit consent and authorization. Historical evaluation uses a small labeled dataset and does not establish general model accuracy.

## Browser smoke tests

The Browser smoke tests workflow builds the SPA and starts a local FastAPI server in mock mode. Chromium checks the review, queue and how-it-works routes at desktop and mobile sizes, the maintainer footer, mobile navigation and page width. Screenshots are uploaded as CI artifacts. This is a smoke test, not a comprehensive accessibility or visual quality audit.
