"""FastAPI backend for CodeVerity AI. Wraps app/core and serves the built frontend.

Run:  uvicorn api.server:app --reload --port 8000
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")  # local secrets (git-ignored); real env vars still win

from fastapi import FastAPI, HTTPException, Request, Response  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, Field, field_validator  # noqa: E402

from app.core.diff_parser import parse_diff  # noqa: E402
from app.core.github import GitHubError, fetch_pr, parse_pr_url  # noqa: E402
from app.core.llm_reviewer import ReviewMeta, ReviewResult, get_secret  # noqa: E402
from app.core.pipeline import SAMPLES_DIR, Submission, analyze, load_samples, preload_samples  # noqa: E402
from app.core.rubric import TRACKS, WEEKS  # noqa: E402
from app.core.similarity import DEFAULT_THRESHOLD  # noqa: E402
from app.core.triage import severity_counts  # noqa: E402
from api.session import Sessions, MAX_USER_REVIEWS  # noqa: E402

DIST = ROOT / "frontend" / "dist"
MAX_DIFF_BYTES = 300_000
RATE_LIMIT = 30           # reviews per IP per hour (protects LLM quota on a public demo)

app = FastAPI(
    title="CodeVerity AI API",
    version="1.0.0",
    description="AI-assisted pull request review and mentor triage. Maintained by Brajesh Kumar. Automated recommendations are advisory.",
    contact={"name": "Brajesh Kumar", "url": "https://github.com/brajesh31-dev/CodeVerity-AI"},
    license_info={"name": "MIT", "url": "https://github.com/brajesh31-dev/CodeVerity-AI/blob/main/LICENSE"},
)
sessions = Sessions()
_hits: dict[str, deque] = defaultdict(deque)
_lock = threading.Lock()
CACHE_TTL = 300  # seconds
MAX_BODY_BYTES = 2_000_000


class ApiBoundary:
    """Bound JSON body size even without Content-Length; reject cross-site writes."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].startswith("/api/"):
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        async def private_send(message):
            if message["type"] == "http.response.start":
                message["headers"] = list(message.get("headers", [])) + [(b"cache-control", b"no-store"), (b"x-content-type-options", b"nosniff")]
            await send(message)
        if scope["method"] == "POST":
            origin = headers.get(b"origin")
            host = headers.get(b"host", b"").decode("latin-1")
            allowed = {f"{scope['scheme']}://{host}"}
            for name in ("CODEVERITY_DEV_ORIGIN", "CODEVERITY_PUBLIC_ORIGIN"):
                if os.getenv(name):
                    allowed.add(os.environ[name])
            if headers.get(b"sec-fetch-site") == b"cross-site" or (origin and origin.decode("latin-1") not in allowed):
                return await JSONResponse({"detail": "Cross-site writes are not allowed."}, status_code=403)(scope, receive, private_send)
            body = bytearray()
            while True:
                chunk = await receive()
                if chunk["type"] == "http.disconnect":
                    return
                body.extend(chunk.get("body", b""))
                if len(body) > MAX_BODY_BYTES:
                    return await JSONResponse({"detail": "Request body too large."}, status_code=413)(scope, receive, private_send)
                if not chunk.get("more_body", False):
                    break
            sent = False
            original_receive = receive
            async def replay():
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": bytes(body), "more_body": False}
                return await original_receive()
            receive = replay
        await self.app(scope, receive, private_send)


app.add_middleware(ApiBoundary)


def live_enabled() -> bool:
    return os.getenv("CODEVERITY_ENABLE_LIVE") == "1"



# ------------------------------------------------------------------ models
class ReviewRequest(BaseModel):
    pr_url: str | None = Field(None, max_length=500, description="Public GitHub PR URL")
    diff: str | None = Field(None, description="Unified diff text")
    sample_id: str | None = Field(None, max_length=100, description="Id of a bundled sample PR")
    track: str = TRACKS[0]
    week: str = list(WEEKS)[0]
    intern: str = Field("anonymous", max_length=100)
    title: str = Field("", max_length=500)
    commits: list[str] = Field(default_factory=list, max_length=50)
    consent_live: bool = False

    @field_validator("commits")
    @classmethod
    def validate_commits(cls, value):
        if any(len(c) > 2000 for c in value):
            raise ValueError("Commit messages must be at most 2000 characters each")
        return value


class DiffLine(BaseModel):
    n: int | None
    kind: str  # add | del | ctx
    text: str


class DiffFile(BaseModel):
    path: str
    language: str
    lines: list[DiffLine]
    truncated: bool = False


class ReviewResponse(BaseModel):
    critical: int = 0   # static findings + LLM inline comments
    warnings: int = 0
    info: int = 0
    cached: bool = False
    served_in_s: float | None = None   # wall time of this request when served from cache
    id: str
    intern: str
    track: str
    week: str
    title: str
    source: str
    created_at: str
    languages: list[str]
    n_files: int
    added: int
    removed: int
    review: ReviewResult
    meta: ReviewMeta
    findings: list[dict]
    similarity_top: float
    similar_to: str | None
    similarity_flag: bool
    final_triage: str
    priority: float
    reasons: list[str]
    minutes_saved: float
    pipeline_latency_s: float
    diff_files: list[DiffFile]


class QueueItem(BaseModel):
    id: str
    title: str
    intern: str
    track: str
    week: str
    source: str
    score: float
    triage: str
    priority: float
    critical: int
    warnings: int
    info: int
    similarity_top: float
    similar_to: str | None
    similarity_flag: bool
    reasons: list[str]
    created_at: str


class Stats(BaseModel):
    total: int
    triage: dict[str, int]
    auto_approved_pct: float
    blockers: int
    copy_flags: int
    avg_score: float
    minutes_saved: float
    hours_saved: float
    avg_latency_s: float


class Health(BaseModel):
    status: str
    mode: str  # live | mock
    providers: list[str]
    github_token: bool
    tracks: list[str]
    weeks: list[str]


class SampleMeta(BaseModel):
    id: str
    title: str
    intern: str
    track: str
    week: str
    commits: list[str]


class SampleDetail(SampleMeta):
    diff: str


# ------------------------------------------------------------------ helpers
class _F:  # adapter: stored findings are dicts, severity_counts wants .severity
    def __init__(self, d: dict):
        self.severity = d["severity"]


def _diff_files(diff_text: str, limit: int = 400) -> list[DiffFile]:
    out = []
    for f in parse_diff(diff_text).files:
        lines, truncated = [], False
        for h in f.hunks:
            for ln in h.lines:
                if len(lines) >= limit:
                    truncated = True
                    break
                lines.append(DiffLine(n=ln.new_no if ln.kind != "del" else ln.old_no, kind=ln.kind, text=ln.text))
        out.append(DiffFile(path=f.path, language=f.language, lines=lines, truncated=truncated))
    return out


def _diff_for(sub: Submission, session) -> str:
    if sub.id in session.diffs:
        return session.diffs[sub.id]
    p = SAMPLES_DIR / f"{sub.id}.diff"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _to_response(sub: Submission, session, flag_threshold: float = DEFAULT_THRESHOLD, **extra) -> ReviewResponse:
    d = sub.model_dump(exclude={"added_code", "commits"})
    c = severity_counts([_F(f) for f in sub.findings], sub.review)
    return ReviewResponse(**d, critical=c["critical"], warnings=c["warning"], info=c["info"], **extra,
                          similarity_flag=sub.similarity_top >= flag_threshold,
                          diff_files=_diff_files(_diff_for(sub, session)))


def _rate_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with _lock:
        for addr, hits in list(_hits.items()):
            while hits and now - hits[0] > 3600:
                hits.popleft()
            if not hits:
                del _hits[addr]
        if ip not in _hits and len(_hits) >= 2048:
            raise HTTPException(503, "Review capacity reached.")
        q = _hits[ip]
        while q and now - q[0] > 3600:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            raise HTTPException(429, f"Rate limit reached ({RATE_LIMIT} reviews/hour). Try again later.")
        q.append(now)


# ------------------------------------------------------------------ routes
@app.get("/api/health", response_model=Health)
def health() -> Health:
    providers = [n for n, k in (("groq", "GROQ_API_KEY"), ("gemini", "GEMINI_API_KEY")) if live_enabled() and get_secret(k)]
    return Health(status="ok", mode="live" if providers else "mock", providers=providers,
                  github_token=bool(get_secret("GITHUB_TOKEN")), tracks=TRACKS, weeks=list(WEEKS))


@app.post("/api/review", response_model=ReviewResponse)
def review(req: ReviewRequest, request: Request, response: Response) -> ReviewResponse:
    if req.track not in TRACKS:
        raise HTTPException(422, f"Unknown track '{req.track}'. Choose one of: {', '.join(TRACKS)}.")
    if req.week not in WEEKS:
        raise HTTPException(422, f"Unknown roadmap stage '{req.week}'.")
    if sum(bool(v and v.strip()) for v in (req.sample_id, req.pr_url, req.diff)) != 1:
        raise HTTPException(422, "Provide exactly one PR URL, diff, or sample_id.")
    _rate_limit(request)
    title, commits, intern, source, sub_id = req.title, req.commits, req.intern or "anonymous", "user", None
    diff_text = (req.diff or "").strip("\n")

    if req.sample_id:
        meta = next((m for m in load_samples() if m["id"] == req.sample_id), None)
        if not meta:
            raise HTTPException(404, f"Sample '{req.sample_id}' not found.")
        diff_text = (SAMPLES_DIR / f"{meta['id']}.diff").read_text(encoding="utf-8")
        title, commits, intern, source, sub_id = meta["title"], meta["commits"], meta["intern"], "sample", meta["id"]
    elif req.pr_url and req.pr_url.strip():
        try:
            parse_pr_url(req.pr_url)
        except GitHubError as e:
            raise HTTPException(422, str(e))
        try:
            pr = fetch_pr(req.pr_url.strip())
        except GitHubError as e:
            msg = str(e)
            code = 429 if "rate limit" in msg.lower() else 404 if "not found" in msg.lower() else 413 if "too large" in msg.lower() else 403 if "public repositories" in msg.lower() else 502
            raise HTTPException(code, msg)
        diff_text, title, commits, intern, source = pr.diff, pr.title, pr.commits, pr.author or intern, "github"
    elif not diff_text:
        raise HTTPException(422, "Provide a PR URL, a diff, or a sample_id.")

    if len(diff_text.encode("utf-8")) > MAX_DIFF_BYTES:
        raise HTTPException(413, f"Diff too large (> {MAX_DIFF_BYTES // 1000} KB). Split the PR into smaller ones.")
    if not parse_diff(diff_text).files:
        raise HTTPException(422, "That does not look like a unified diff (no files found). Paste the output of `git diff`.")
    title, intern = title[:500], intern[:100]
    commits = [c[:2000] for c in commits[:50]]
    # Sample reviews remain mock; live mode requires explicit permission and consent.
    force_mock = source == "sample" or not (live_enabled() and req.consent_live)
    key = hashlib.sha256(json.dumps([req.track, req.week, diff_text, title, commits, intern, source, sub_id, force_mock],
                                    ensure_ascii=False).encode()).hexdigest()
    session = sessions.get(request, response)
    with session.lock:
        store = session.store
        t_req = time.perf_counter()
        hit = session.cache.get(key)
        if hit and time.monotonic() - hit[0] < CACHE_TTL:
            cached = next((x for x in store.items if x.id == hit[1]), None)
            if cached:
                return _to_response(cached, session, cached=True, served_in_s=round(time.perf_counter() - t_req, 3))
        if source != "sample" and sum(x.source != "sample" for x in store.items) >= MAX_USER_REVIEWS:
            raise HTTPException(429, "Session review limit reached. Reset your session to continue.")
        sub = analyze(diff_text, req.track, req.week, store, title=title, commits=commits, intern=intern,
                      source=source, sub_id=sub_id, force_mock=force_mock)
        if sub.source != "sample":
            session.diffs[sub.id] = diff_text
        # Similarity depends on the current corpus, so invalidate older results after a write.
        session.cache.clear()
        if not sub.meta.demo_fallback:
            session.cache[key] = (time.monotonic(), sub.id)
        return _to_response(sub, session)


@app.get("/api/reviews/{sub_id}", response_model=ReviewResponse)
def get_review(sub_id: str, request: Request) -> ReviewResponse:
    session = sessions.get(request)
    with session.lock:
        sub = next((s for s in session.store.items if s.id == sub_id), None)
        if not sub:
            raise HTTPException(404, "Review not found.")
        return _to_response(sub, session)


@app.get("/api/queue", response_model=list[QueueItem])
def queue(request: Request, triage: str | None = None) -> list[QueueItem]:
    items = sorted(sessions.get(request).store.items, key=lambda s: -s.priority)
    cnt = {s.id: severity_counts([_F(f) for f in s.findings], s.review) for s in items}
    return [QueueItem(
        id=s.id, title=s.title, intern=s.intern, track=s.track, week=s.week, source=s.source,
        score=s.review.overall_score, triage=s.final_triage, priority=s.priority,
        critical=cnt[s.id]["critical"], warnings=cnt[s.id]["warning"], info=cnt[s.id]["info"],
        similarity_top=s.similarity_top, similar_to=s.similar_to,
        similarity_flag=s.similarity_top >= DEFAULT_THRESHOLD, reasons=s.reasons, created_at=s.created_at,
    ) for s in items if not triage or s.final_triage == triage]


@app.get("/api/stats", response_model=Stats)
def stats(request: Request) -> Stats:
    items = sessions.get(request).store.items
    n = len(items)
    dist = {k: sum(s.final_triage == k for s in items) for k in ("AUTO_APPROVE", "NEEDS_MENTOR", "BLOCKER")}
    mins = sum(s.minutes_saved for s in items)
    return Stats(
        total=n, triage=dist, auto_approved_pct=round(100 * dist["AUTO_APPROVE"] / n, 1) if n else 0.0,
        blockers=dist["BLOCKER"], copy_flags=sum(s.similarity_top >= DEFAULT_THRESHOLD for s in items),
        avg_score=round(sum(s.review.overall_score for s in items) / n, 2) if n else 0.0,
        minutes_saved=round(mins, 1), hours_saved=round(mins / 60, 1),
        avg_latency_s=round(sum(s.pipeline_latency_s for s in items) / n, 3) if n else 0.0)


@app.get("/api/samples", response_model=list[SampleMeta])
def samples() -> list[SampleMeta]:
    return [SampleMeta(**{k: m[k] for k in ("id", "title", "intern", "track", "week", "commits")}) for m in load_samples()]


@app.get("/api/samples/{sample_id}", response_model=SampleDetail)
def sample(sample_id: str) -> SampleDetail:
    m = next((m for m in load_samples() if m["id"] == sample_id), None)
    if not m:
        raise HTTPException(404, f"Sample '{sample_id}' not found.")
    diff = (SAMPLES_DIR / f"{sample_id}.diff").read_text(encoding="utf-8")
    return SampleDetail(**{k: m[k] for k in ("id", "title", "intern", "track", "week", "commits")}, diff=diff)


@app.post("/api/reset")
def reset(request: Request) -> dict:
    """Reset only the caller's existing anonymous session."""
    session = sessions.get(request)
    if session is sessions.samples:
        raise HTTPException(403, "No active review session to reset.")
    with session.lock:
        session.store.reset()
        session.diffs.clear()
        session.cache.clear()
        preload_samples(session.store)
        return {"ok": True, "total": len(session.store.items)}


REPORTS = {"AI_Opportunity_Report.md": ROOT / "docs" / "AI_Opportunity_Report.md",
           "Technical_Approach.md": ROOT / "docs" / "Technical_Approach.md",
           "results.md": ROOT / "eval" / "results.md"}


@app.get("/reports/{name}", include_in_schema=False)
def report(name: str):
    path = REPORTS.get(name)
    if not path or not path.exists():
        raise HTTPException(404, "Report not found.")
    return FileResponse(path, media_type="text/markdown; charset=utf-8", content_disposition_type="inline")


# ------------------------------------------------------------------ frontend (SPA)
if (DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def spa(full_path: str):
    if full_path.startswith("api/"):
        return JSONResponse({"detail": "Not found"}, status_code=404)
    target = (DIST / full_path).resolve()
    if full_path and DIST in target.parents and target.is_file():
        return FileResponse(target)
    index = DIST / "index.html"
    if index.exists():
        return FileResponse(index)
    return JSONResponse({"detail": "Frontend not built. Run `npm run build` in frontend/ or use /docs for the API."},
                        status_code=404)
