# Installation

## Requirements

Use Python 3.12 and Node.js 22, the versions exercised by Application CI. Git and a terminal are required. No model credentials are needed for mock mode.

## Clone and prepare

~~~bash
git clone https://github.com/brajesh31-dev/CodeVerity-AI.git
cd CodeVerity-AI
python -m venv .venv
~~~

Activate with `source .venv/bin/activate` on POSIX or `.venv\Scripts\Activate.ps1` in Windows PowerShell.

~~~bash
python -m pip install -r requirements.txt
cd frontend
npm ci
npm run build
cd ..
python -m uvicorn api.server:app --port 8000
~~~

Visit http://localhost:8000/ and http://localhost:8000/docs for OpenAPI. Run `npm run dev` inside frontend/ alongside the API for development. Alternatively, `streamlit run app/main.py` starts the Streamlit interface.

## Configuration

Copy .env.example to .env only if configuration is needed. Keep CODEVERITY_ENABLE_LIVE=0 for local evaluation; set secure cookies only when using HTTPS. Never commit secrets. See [configuration](docs/configuration.md).

## Verify

Run `python -m pytest -q`, `python scripts/check_docs.py` and the frontend build. Use the bundled synthetic samples before testing authorized public PRs. If the SPA returns 404, ensure frontend/dist was generated before starting the backend.
