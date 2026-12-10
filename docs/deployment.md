# Deployment preparation

A static project description can be hosted separately from the review application. GitHub Pages cannot run FastAPI or Streamlit. The local application is intended for a Python-capable host or container service; the React build can be served by the backend. Do not publish the executable application before source rights, dependency and security review are complete.

Before deployment, use an isolated environment, build and verify the frontend, run API tests, require HTTPS, configure secure cookies and keep live model requests disabled by default. Never include credentials or review data in deployment artifacts. Verify actual health and browser behavior before publishing a live URL.
