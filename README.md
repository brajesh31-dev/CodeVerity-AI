# CodeVerity AI

![CodeVerity AI branding](assets/branding/banner.svg)

Maintained by **Brajesh Kumar** ([brajesh31-dev](https://github.com/brajesh31-dev), formerly brajesh31) · [Portfolio](https://brajesh31.com/) · [MIT License](LICENSE).

[![Application CI](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/ci.yml) [![Documentation checks](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/docs-check.yml/badge.svg)](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/docs-check.yml) [![Browser tests](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/browser-smoke.yml/badge.svg)](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/browser-smoke.yml) [![Container checks](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/container-ci.yml/badge.svg)](https://github.com/brajesh31-dev/CodeVerity-AI/actions/workflows/container-ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

The full hardened source has been imported. Historical reports and evaluation artifacts are retained with their provenance.

**AI-assisted first-pass pull request review and mentor triage, with static checks, structured feedback and code similarity analysis.**

- **Project showcase:** [Live on GitHub Pages](https://brajesh31-dev.github.io/CodeVerity-AI/) — verified static documentation and real application screenshots.
- **Full application:** [Launch CodeVerity AI](https://codeverity-ai.onrender.com/) — live React + FastAPI service in mock mode.
- **API:** [Interactive documentation](https://codeverity-ai.onrender.com/docs) · [Health](https://codeverity-ai.onrender.com/api/health).
- **🧪 First review:** [Walk through a bundled sample in mock mode](docs/review-workflow.md).

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/brajesh31-dev/CodeVerity-AI)
- **Reports:** [AI Opportunity Report](docs/AI_Opportunity_Report.md) · [Technical Approach](docs/Technical_Approach.md) · [Evaluation results](eval/results.md)

## Table of contents

- [Overview and features](#why)
- [Sample review and mentor triage](docs/review-workflow.md)
- [Application architecture](#application-architecture)
- [Technology stack](#technology-stack)
- [Quickstart](#quickstart-react-frontend--fastapi-recommended)
- [Streamlit fallback](#streamlit-fallback-demo)
- [Security hardening](#security-hardening-and-verification)
- [Environment variables](#environment-variables)
- [Project structure](#project-structure)
- [Render deployment](#render-deployment)
- [Streamlit deployment](#streamlit-deployment)
- [Evaluation results](#evaluation-results)
- [Known limitations](#known-limitations)
- [Documentation and maintenance](#documentation-and-maintenance)
- [License](#license)

## Current application screenshots

| Review (intern view) | Mentor queue | How it works |
|---|---|---|
| ![Review page](docs/img/review.png) | ![Mentor queue](docs/img/queue.png) | ![How it works](docs/img/how.png) |

These are actual Chromium captures of the CodeVerity AI React + FastAPI application in mock mode, with Brajesh Kumar branding. All three previous screenshots were replaced. [Capture provenance](docs/img/CAPTURE.md) records the source commit and successful browser run.

| Mobile review | Mobile queue | Mobile guide |
|---|---|---|
| ![Mobile review](docs/img/mobile-review.png) | ![Mobile mentor queue](docs/img/mobile-queue.png) | ![Mobile guide](docs/img/mobile-how.png) |

The interface uses indigo design tokens in [theme.ts](frontend/src/theme.ts). The Streamlit interface remains available as an alternative.

## Why

Engineering mentors can face large queues of pull requests. CodeVerity AI provides first-pass feedback, flags possible similarity and prioritizes human review. The historical opportunity report includes modeled savings for a particular mentoring scenario; these are assumptions, not independently measured results. See [provenance](PROVENANCE.md).

## Features

- **Input:** public GitHub PR URL (REST API, optional token) or pasted diff, plus track and roadmap-week selectors.
- **Deterministic checks:** hardcoded secrets, SQL injection, debug leftovers, TODOs, missing tests, N+1 queries, unlocked thread state, huge PRs, bad commit messages.
- **LLM rubric review** (correctness, code quality, security, testing, roadmap alignment) with strict, pydantic-validated JSON, inline comments with suggestions, and triage `AUTO_APPROVE | NEEDS_MENTOR | BLOCKER`. Groq (gpt-oss-120b) → Gemini 2.5 flash fallback → **deterministic mock mode**, for fallback when provider calls fail.
- **Hallucination guard:** comments pointing at lines that are not in the diff are dropped.
- **Similarity detection:** TF-IDF char n-grams over normalized code (heuristic; not proof of copying).
- **Mentor dashboard:** priority-sorted queue, triage badges, copy flags, estimated mentor-minutes saved.
- **Evaluation + tests:** labeled samples, `eval/run_eval.py`, Python unit and API tests (core + API).

## Application architecture

~~~mermaid
flowchart LR
  UI[React or Streamlit UI] --> API[FastAPI or local pipeline]
  API --> P[Parse unified diff]
  P --> S[Static checks]
  P --> C[Similarity analysis]
  P --> L[Mock or opt-in LLM review]
  S --> T[Priority and triage]
  C --> T
  L --> T
  T --> Q[Session-local mentor queue]
  Q --> H[Human decision]
~~~

The API fetches verified public pull requests only, or accepts bounded pasted diffs. It normalizes comments to valid lines and assigns an advisory priority. Each anonymous browser session has its own in-memory store; it is not a production account authentication system.

## Technology stack

| Layer | Technology |
| --- | --- |
| Browser | React, TypeScript, Vite, Tailwind CSS |
| API | FastAPI, Pydantic, Uvicorn |
| Local demo | Streamlit |
| Similarity | Scikit-learn, TF-IDF character n-grams, cosine similarity |
| Providers | Groq, Gemini and deterministic mock mode |
| Testing | pytest, HTTPX |
| Deployment | Multi-stage Docker build and Render configuration |

## Quickstart: React frontend + FastAPI (recommended)

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Option A: one process (build the frontend once, FastAPI serves it at http://localhost:8000)
cd frontend && npm ci && npm run build && cd ..
uvicorn api.server:app --port 8000

# Option B: hot-reload development (two terminals)
uvicorn api.server:app --reload --port 8000     # backend
cd frontend && npm run dev                      # http://localhost:5173, Vite proxies /api to :8000
```

Interactive API docs: `http://localhost:8000/docs`. Endpoints: `POST /api/review`, `GET /api/queue`, `GET /api/stats`, `GET /api/samples[/{id}]`, `GET /api/reviews/{id}`, `GET /api/health`, `POST /api/reset`.

Mock mode is the default, even if provider keys exist. Each browser session has its own queue with 10 bundled samples; reviews are in memory only. Live mode requires operator opt-in and explicit user consent. See [security boundaries](SECURITY.md).

## Streamlit fallback demo

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/main.py
```

Mock mode is the default. Each Streamlit session has its own in-memory review store and 10 bundled sample PRs.

```bash
pytest -q                      # unit tests
python eval/run_eval.py --live  # live LLM on synthetic + real PRs (needs a key) -> eval/results.md
python eval/run_eval.py --mock  # deterministic mock baseline
python data/build_samples.py   # regenerate sample diffs
```

## Security hardening and verification

56 Python tests passed in the local preparation environment, including 12 new regression cases. This is not a production authentication system. The imported baseline subsequently passed Python CI and the TypeScript/Vite production build on GitHub Actions. The Chromium desktop/mobile smoke test subsequently passed for all three routes. The GitHub Pages showcase is deployed and passed its public asset health checks; the production Docker checks passed and Render reports the full application live. The release workflow performs independent public endpoint and session-isolation checks. Read [SECURITY.md](SECURITY.md) for the implemented controls and limits.

## Environment variables

Read from the environment, a git-ignored `.env` file (loaded with python-dotenv), or `.streamlit/secrets.toml` (see [`.streamlit/secrets.toml.example`](.streamlit/secrets.toml.example)). All optional.

| Name | Purpose |
|---|---|
| `CODEVERITY_ENABLE_LIVE` | Default 0; set 1 to permit live reviews with consent |
| `CODEVERITY_SECURE_COOKIE` | Set 1 on HTTPS deployments |
| `CODEVERITY_PUBLIC_ORIGIN` | Exact trusted public HTTPS origin if required by reverse proxy |
| `CODEVERITY_DEV_ORIGIN` | Exact local Vite origin if required |
| `GROQ_API_KEY` | Primary LLM (default model `openai/gpt-oss-120b`; override with `GROQ_MODEL`) |
| `GEMINI_API_KEY` | Fallback LLM (default `gemini-2.5-flash`; override with `GEMINI_MODEL`) |
| `GITHUB_TOKEN` | Higher GitHub API rate limit when fetching PR URLs |

## Project structure

```
api/server.py           FastAPI: REST API + serves frontend/dist (SPA fallback)
frontend/               Vite + React + TypeScript + Tailwind app (src/theme.ts = CodeVerity AI tokens)
Dockerfile, render.yaml one-service deploy on Render
app/
  main.py               Streamlit fallback UI (Intern view + Mentor dashboard)
  core/
    diff_parser.py      unified diff -> files / hunks / lines / languages
    static_checks.py    heuristic checks
    llm_reviewer.py     prompt, schema, Groq/Gemini/mock, guardrails
    similarity.py       copy detection
    triage.py           priority score + safety rails
    pipeline.py         orchestration + submission store
    github.py           PR fetching
    rubric.py           tracks, roadmap stages, rubric text
data/samples/           10 labeled sample diffs + manifest.json
data/build_samples.py   sample generator
eval/                   run_eval.py, results.md
tests/                  pytest suite
docs/                   AI_Opportunity_Report.md, Technical_Approach.md
```

## Render deployment

1. Confirm the latest Python and frontend verification before deploying.
2. Use the Deploy to Render button above, or in Render choose **New → Blueprint** and select the repo. `render.yaml` defines one Docker web service (the [`Dockerfile`](Dockerfile) builds the frontend with `npm ci && npm run build`, installs the Python requirements, and starts `uvicorn api.server:app --host 0.0.0.0 --port $PORT`).
3. Keep mock mode enabled for a public demo; configure any optional credentials only in the hosting platform settings. Keep secure cookies enabled on HTTPS. Review [security boundaries](SECURITY.md) before enabling live mode.
4. After deploying your own instance, check its `/api/health` endpoint. The maintained instance is [codeverity-ai.onrender.com](https://codeverity-ai.onrender.com/). Free instances sleep when idle, so the first request can take about a minute.

The public endpoint limits each IP to 30 reviews per hour to protect your LLM quota. The How it works page links to this repository by default; set `VITE_REPO_URL` at build time to override the destination.

## Streamlit deployment

1. Confirm local verification and production requirements. 2. On share.streamlit.io choose **New app**, pick the repo, branch `main`, main file `app/main.py`. 3. (Optional) In **Advanced settings → Secrets** paste your keys in the format of `secrets.toml.example`. 4. Deploy, then paste the URL at the top of this README.

## Evaluation results

Full tables, labeling criteria and failure notes: [`eval/results.md`](eval/results.md). Mock baseline and live model are reported separately (2026-11-20; 10 synthetic PRs + 5 real public GitHub PRs, labeled by the author).

| | Mock baseline (rule-based) | Live: Groq `openai/gpt-oss-120b` + Gemini fallback |
|---|---|---|
| Seeded issues found (synthetic) | 11/11 | 11/11 |
| Triage accuracy, synthetic / real | 10/10 / 3/5 | 9/10 / 3/5 |
| False escalations of clean PRs, synthetic / real | 0/3 / 0/3 | 0/3 / 1/3 |
| Latency per PR (p50) | ~0.01 s | 8.6 s synthetic / 18.9 s real (free-tier 429 retries and fallbacks inflate this; unthrottled calls took 2-4 s) |
| Cost per PR | $0 | ≈ $0.0009 measured (≈ $39 per 42,000-PR cohort) |

Live triage is noisy on borderline PRs (a different PR failed in each of three runs), so treat it as indicative on a 15-PR set. `llama-3.3-70b-versatile` is no longer served by Groq, hence the model change. Details: [Technical Approach §6](docs/Technical_Approach.md).

## Known limitations

The set is tiny and labeled by one person; the mock reviewer is rule-based and the live model's triage varies between runs. See [Technical Approach §6 and §10](docs/Technical_Approach.md).

## Documentation and maintenance

| Guide | Purpose |
| --- | --- |
| [Documentation index](docs/README.md) | Technical and governance navigation |
| [Security](SECURITY.md) | Security boundaries and responsible reporting |
| [Testing](docs/testing.md) | Regression checks and verification |
| [Deployment](docs/deployment.md) | Docker and hosting |
| [Privacy](PRIVACY.md) | Code and review data handling |
| [Contributing](CONTRIBUTING.md) | Development process |
| [Changelog](CHANGELOG.md) | Version history |
| [Roadmap](ROADMAP.md) | Next engineering milestones |
| [Maintainers](MAINTAINERS.md) | Brajesh Kumar, project maintainer |
| [Installation](INSTALLATION.md) | Detailed local setup |
| [FAQ](FAQ.md) | Common questions |
| [Architecture](docs/architecture.md) | Component responsibilities |
| [API reference](docs/api-reference.md) | Endpoints and behavior |
| [Configuration](docs/configuration.md) | Environment variables |
| [SEO](docs/seo.md) | Branding and discoverability |
| [Authors](AUTHORS.md) | Current maintenance and attribution |
| [Agent guide](AGENTS.md) | Engineering guardrails |
| [Citation](CITATION.cff) | Software citation |

## License

[MIT](LICENSE) — Copyright (c) 2026 Brajesh Kumar for project-owned material. Historical attribution and applicable external evaluation notices are preserved in [PROVENANCE.md](PROVENANCE.md) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
