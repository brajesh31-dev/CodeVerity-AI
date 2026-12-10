# Deployment

The application requires a Python-capable host. GitHub Pages cannot execute FastAPI or Streamlit. Use the [Dockerfile](../Dockerfile) and [Render blueprint](../render.yaml).

~~~bash
docker build -t codeverity-ai .
docker run --rm -p 8000:8000 codeverity-ai
~~~

Use [Deploy to Render](https://render.com/deploy?repo=https://github.com/brajesh31-dev/CodeVerity-AI) to connect the repository to a Render Blueprint and verify the Docker build and /api/health. Keep live inference disabled by default, use HTTPS secure cookies, and configure approved origins. Do not expose credentials or private submissions. The Streamlit alternative runs app/main.py. Production deployment requires further work on authentication, shared storage, and rate controls. The [GitHub Pages showcase](https://brajesh31-dev.github.io/CodeVerity-AI/) is verified live; it is not an execution environment for the API. The Render application URL is not yet verified.

## Showcase publishing

The Publish CodeVerity showcase workflow selects a successful browser smoke-test run from main, validates that the captured application source matches the current source, replaces desktop screenshots, adds mobile screenshots, records capture provenance, uploads a restricted public artifact and verifies the Pages deployment. The showcase does not host review data, API keys or the Python backend.

## Full application acceptance

Verify the actual Render service URL, /api/health, the review page and session isolation using synthetic samples. Only then add the full application URL to README and repository metadata. Do not use the showcase URL as the API base.
