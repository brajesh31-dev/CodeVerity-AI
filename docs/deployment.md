# Deployment

The application requires a Python-capable host. GitHub Pages cannot execute FastAPI or Streamlit. Use the [Dockerfile](../Dockerfile) and [Render blueprint](../render.yaml).

~~~bash
docker build -t codeverity-ai .
docker run --rm -p 8000:8000 codeverity-ai
~~~

Use [Deploy to Render](https://render.com/deploy?repo=https://github.com/brajesh31-dev/CodeVerity-AI) to connect the repository to a Render Blueprint and verify the Docker build and /api/health. Keep live inference disabled by default, use HTTPS secure cookies, and configure approved origins. Do not expose credentials or private submissions. The Streamlit alternative runs app/main.py. Production deployment requires further work on authentication, shared storage, and rate controls. The [GitHub Pages showcase](https://brajesh31-dev.github.io/CodeVerity-AI/) is verified live; it is not an execution environment for the API. The [Render application](https://codeverity-ai.onrender.com/) is provisioned and reported live by Render. Hosting logs confirmed HTTP 200 responses for the homepage, health endpoint and assets.

## Showcase publishing

The Publish CodeVerity showcase workflow selects a successful browser smoke-test run from main, validates that the captured application source matches the current source, replaces desktop screenshots, adds mobile screenshots, records capture provenance, uploads a restricted public artifact and verifies the Pages deployment. The showcase does not host review data, API keys or the Python backend.

## Full application acceptance

The release workflow validates the maintained service URL, `/api/health`, the frontend routes, secure cookies and session isolation using synthetic samples. The maintained service uses the free plan in Singapore, auto-deploys from main and operates in mock mode. Do not use the showcase URL as the API base. Free services may sleep when idle; cold starts can take longer than warm requests.
