# Deployment

The application requires a Python-capable host. GitHub Pages cannot execute FastAPI or Streamlit. Use the [Dockerfile](../Dockerfile) and [Render blueprint](../render.yaml).

~~~bash
docker build -t codeverity-ai .
docker run --rm -p 8000:8000 codeverity-ai
~~~

Connect the repository to a Render Blueprint and verify the Docker build and /api/health. Keep live inference disabled by default, use HTTPS secure cookies, and configure approved origins. Do not expose credentials or private submissions. The Streamlit alternative runs app/main.py. Production deployment requires further work on authentication, shared storage, and rate controls. No live URL has been verified yet.
