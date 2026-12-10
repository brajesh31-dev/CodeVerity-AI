# Configuration reference

| Variable | Effect | Safe default |
| --- | --- | --- |
| CODEVERITY_ENABLE_LIVE | Permit live inference with consent | 0 |
| CODEVERITY_SECURE_COOKIE | Force secure session cookies | 0 locally; 1 on HTTPS |
| CODEVERITY_PUBLIC_ORIGIN | Approved public origin | Unset |
| CODEVERITY_DEV_ORIGIN | Approved development origin | Unset |
| GROQ_API_KEY | Primary provider credential | Unset |
| GROQ_MODEL | Primary model override | Provider default in source |
| GEMINI_API_KEY | Fallback provider credential | Unset |
| GEMINI_MODEL | Fallback model override | Provider default in source |
| GITHUB_TOKEN | Optional public GitHub API access | Unset |
| VITE_REPO_URL | Frontend source link override | CodeVerity-AI repository |

The backend reads .env at startup. Process environment takes precedence. Streamlit also supports local secrets.toml; use the checked-in example rather than committing real credentials. VITE variables are public build-time configuration: never put secrets in them.

Set trusted origins to exact scheme, host and port. Do not use wildcard origins for write requests. Keep mock mode on for a public demonstration.
