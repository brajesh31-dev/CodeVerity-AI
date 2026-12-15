import pytest
from fastapi.testclient import TestClient

from app.core.pipeline import Store, preload_samples
from api import server

from .test_static_checks import mk

VULN = mk("app/s.py", "import sqlite3", 'cur.execute(f"SELECT * FROM u WHERE n = {n}")')


@pytest.fixture()
def client(tmp_path, monkeypatch):
    for k in ("GROQ_API_KEY", "GEMINI_API_KEY", "GITHUB_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.delenv("CODEVERITY_ENABLE_LIVE", raising=False)
    monkeypatch.setattr(server, "sessions", server.Sessions())
    server._hits.clear()
    return TestClient(server.app)


def test_health_mock_mode(client):
    j = client.get("/api/health").json()
    assert j["status"] == "ok" and j["mode"] == "mock" and j["providers"] == []
    assert "Python Backend" in j["tracks"]


def test_review_pasted_diff_mock(client):
    r = client.post("/api/review", json={"diff": VULN, "track": "Python Backend",
                                         "week": "Weeks 5-6: Core architecture (auth, DB, APIs)"})
    assert r.status_code == 200
    j = r.json()
    assert j["final_triage"] == "BLOCKER" and j["meta"]["provider"] == "mock"
    assert any(f["rule"] == "sql-injection" for f in j["findings"])
    assert j["review"]["inline_comments"][0]["line"] == 2
    assert j["diff_files"][0]["lines"][1]["kind"] == "add"
    # appears in queue and stats
    ids = [q["id"] for q in client.get("/api/queue").json()]
    assert j["id"] in ids
    assert client.get("/api/stats").json()["total"] == 11


def test_review_sample_and_copy_flag(client):
    r = client.post("/api/review", json={"sample_id": "s08-lru-cache-copied", "track": "AI & Vector Intelligence",
                                         "week": "Weeks 3-4: Bug hunting & testing"})
    j = r.json()
    assert r.status_code == 200 and j["similarity_flag"] and j["similar_to"] == "s07-lru-cache-original"
    assert j["final_triage"] == "NEEDS_MENTOR"


@pytest.mark.parametrize("body,code", [
    ({}, 422),                                                        # nothing provided
    ({"diff": "hello world"}, 422),                                   # not a diff
    ({"pr_url": "https://example.com/nope"}, 422),                    # bad PR URL
    ({"diff": VULN, "track": "Nope"}, 422),                           # bad track
    ({"sample_id": "does-not-exist"}, 404),
    ({"diff": "x" * 400_000}, 413),
])
def test_review_errors(client, body, code):
    r = client.post("/api/review", json=body)
    assert r.status_code == code and r.json()["detail"]


def test_github_errors_are_mapped(client, monkeypatch):
    def boom(url):
        raise server.GitHubError("GitHub rate limit hit. Set GITHUB_TOKEN or paste the diff instead.")
    monkeypatch.setattr(server, "fetch_pr", boom)
    r = client.post("/api/review", json={"pr_url": "https://github.com/a/b/pull/1"})
    assert r.status_code == 429 and "rate limit" in r.json()["detail"].lower()


def test_queue_sorted_and_filter(client):
    q = client.get("/api/queue").json()
    assert len(q) == 10
    assert [x["priority"] for x in q] == sorted((x["priority"] for x in q), reverse=True)
    blockers = client.get("/api/queue", params={"triage": "BLOCKER"}).json()
    assert {x["triage"] for x in blockers} == {"BLOCKER"} and len(blockers) == 2


def test_stats(client):
    s = client.get("/api/stats").json()
    assert s["total"] == 10 and s["triage"] == {"AUTO_APPROVE": 3, "NEEDS_MENTOR": 5, "BLOCKER": 2}
    assert s["auto_approved_pct"] == 30.0 and s["hours_saved"] > 0 and s["copy_flags"] == 1


def test_samples_and_review_detail(client):
    assert len(client.get("/api/samples").json()) == 10
    d = client.get("/api/samples/s02-sqli-search").json()
    assert "diff --git" in d["diff"]
    assert client.get("/api/samples/nope").status_code == 404
    assert client.get("/api/reviews/s02-sqli-search").json()["final_triage"] == "BLOCKER"
    assert client.get("/api/reviews/nope").status_code == 404


def test_unknown_api_route_is_json_404(client):
    r = client.get("/api/does-not-exist")
    assert r.status_code == 404 and r.json()["detail"] == "Not found"


def test_store_is_seeded_when_file_missing(tmp_path):
    """Ephemeral hosts (Render) start without data/store.json: the 10 samples must be re-created on startup."""
    from app.core.pipeline import Store, load_samples, preload_samples
    s = Store(tmp_path / "missing" / "store.json")
    assert s.items == []
    preload_samples(s)
    assert len(s.items) == len(load_samples()) == 10
    assert all(x.meta.provider == "mock" for x in s.items)  # seeding never spends LLM quota


def test_groq_429_falls_back_to_gemini_without_retry(monkeypatch):
    from app.core import llm_reviewer as L
    calls = {"groq": 0, "gemini": 0}

    class R:
        ok = False
        status_code = 429
        text = "rate limited"
        headers = {"retry-after": "30"}

    def fake_post(url, **kw):
        calls["groq"] += 1
        return R()

    def fake_gemini(system, user, key, timeout=40):
        calls["gemini"] += 1
        import json
        return json.dumps({"scores": {"correctness": 4, "code_quality": 4, "security": 4, "testing": 4, "roadmap_alignment": 4},
                           "overall_score": 4.0, "summary": "Looks good overall.", "inline_comments": [], "triage": "AUTO_APPROVE"}), 10, 10

    monkeypatch.setenv("GROQ_API_KEY", "x"); monkeypatch.setenv("GEMINI_API_KEY", "y")
    monkeypatch.setattr(L.requests, "post", fake_post)
    monkeypatch.setattr(L, "_call_gemini", fake_gemini)
    import time
    from app.core.diff_parser import parse_diff
    t = time.time()
    res, meta = L.review_pr(parse_diff(VULN), [], "Python Backend", list(L.WEEKS)[0])
    assert meta.provider == "gemini", meta.fallback_errors
    assert calls == {"groq": 1, "gemini": 1} and time.time() - t < 2


def test_all_providers_fail_gives_labeled_demo_fallback(monkeypatch):
    from app.core import llm_reviewer as L
    from app.core.diff_parser import parse_diff

    def boom(*a, **k):
        raise L.requests.Timeout("slow")
    monkeypatch.setenv("GROQ_API_KEY", "x"); monkeypatch.setenv("GEMINI_API_KEY", "y")
    monkeypatch.setattr(L.requests, "post", boom); monkeypatch.setattr(L, "_call_gemini", boom)
    _, meta = L.review_pr(parse_diff(VULN), [], "Python Backend", list(L.WEEKS)[0])
    assert meta.provider == "mock" and meta.demo_fallback and len(meta.fallback_errors) == 2


def test_deadline_skips_providers(monkeypatch):
    from app.core import llm_reviewer as L
    from app.core.diff_parser import parse_diff
    monkeypatch.setenv("GROQ_API_KEY", "x"); monkeypatch.setattr(L, "REVIEW_DEADLINE_S", 0)
    _, meta = L.review_pr(parse_diff(VULN), [], "Python Backend", list(L.WEEKS)[0])
    assert meta.demo_fallback and "budget" in meta.fallback_errors[0]


def test_cache_returns_same_review_instantly(client, monkeypatch):
    body = {"diff": VULN, "track": "Python Backend", "week": "Weeks 5-6: Core architecture (auth, DB, APIs)"}
    a = client.post("/api/review", json=body).json()
    from app.core import pipeline
    monkeypatch.setattr(pipeline, "review_pr", lambda *x, **k: (_ for _ in ()).throw(AssertionError("not cached")))
    b = client.post("/api/review", json=body).json()
    assert a["id"] == b["id"]


def test_counts_include_llm_comments_and_pluralize(client):
    from app.core.llm_reviewer import InlineComment, ReviewResult, Scores
    from app.core.triage import decide, format_counts, severity_counts
    from app.core.static_checks import Finding
    sc = Scores(correctness=3, code_quality=3, security=3, testing=3, roadmap_alignment=3)
    cm = lambda sev: InlineComment(file="a.py", line=1, severity=sev, comment="Some comment", suggestion="")  # noqa: E731
    llm = ReviewResult(scores=sc, overall_score=3.0, summary="Summary text.", triage="NEEDS_MENTOR",
                       inline_comments=[cm("warning")] * 4 + [cm("info")] * 2)
    f = [Finding("todo", "warning", "t", "a.py", 1)]
    c = severity_counts(f, llm)
    assert c == {"critical": 0, "warning": 5, "info": 2}
    assert format_counts(c) == "0 critical · 5 warnings · 2 info"
    assert "1 warning ·" in format_counts({"critical": 0, "warning": 1, "info": 0})
    assert any("5 warnings" in r for r in decide(llm, f).reasons)


def test_cached_response_is_flagged(client):
    body = {"diff": VULN, "track": "Python Backend", "week": "Weeks 5-6: Core architecture (auth, DB, APIs)"}
    a = client.post("/api/review", json=body).json()
    b = client.post("/api/review", json=body).json()
    assert a["cached"] is False and b["cached"] is True and b["served_in_s"] < 1
    assert b["pipeline_latency_s"] == a["pipeline_latency_s"]  # original latency kept for the sub-line
    assert b["critical"] == a["critical"] >= 1 and "warnings" in b
    q = client.get("/api/queue").json()[0]
    assert {"critical", "warnings", "info"} <= q.keys()


def test_anonymous_sessions_are_isolated(client):
    other = TestClient(server.app)
    a = client.post('/api/review', json={'diff': VULN, 'intern': 'alice', 'title': 'Alice private review'})
    assert a.status_code == 200
    sid = a.json()['id']
    assert other.get('/api/reviews/' + sid).status_code == 404
    assert other.get('/api/stats').json()['total'] == 10
    assert all(q['id'] != sid for q in other.get('/api/queue').json())
    assert other.post('/api/reset').status_code == 403
    b = other.post('/api/review', json={'diff': VULN, 'intern': 'bob'})
    assert b.status_code == 200 and b.json()['id'] != sid
    assert other.post('/api/reset').status_code == 200
    assert client.get('/api/reviews/' + sid).status_code == 200
    assert client.post('/api/reset').status_code == 200
    assert client.get('/api/reviews/' + sid).status_code == 404


def test_cookie_and_cache_control(client):
    r = client.post('/api/review', json={'diff': VULN})
    assert r.status_code == 200
    cookie = r.headers['set-cookie'].lower()
    assert 'httponly' in cookie and 'samesite=strict' in cookie and 'path=/api' in cookie
    assert r.headers['cache-control'] == 'no-store'


def test_session_cookie_is_issued_and_refreshed_by_server(client):
    from api.session import COOKIE

    stale = 'browser-session-not-in-store'
    sample_note = "--- a/notes.txt\n+++ b/notes.txt\n@@ -1 +1 @@\n-Today\n+Tomorrow\n"
    first = client.post('/api/review', json={'diff': sample_note}, headers={'Cookie': f'{COOKIE}={stale}'})
    assert first.status_code == 200
    issued = first.cookies[COOKIE]
    assert issued != stale and len(issued) == 43
    assert server.sessions.active[issued].cookie_id == issued

    again = client.post('/api/review', json={'diff': sample_note, 'title': 'Another note'})
    assert again.status_code == 200
    assert again.cookies[COOKIE] == issued
    assert len(server.sessions.active) == 1
    assert client.get('/api/reviews/' + first.json()['id']).status_code == 200


def test_cross_site_mutation_rejected(client):
    assert client.post('/api/review', json={'diff': VULN}, headers={'Origin': 'https://other.example'}).status_code == 403
    assert client.post('/api/reset', headers={'Sec-Fetch-Site': 'cross-site'}).status_code == 403


def test_request_body_limit(client):
    assert client.post('/api/review', content=b'x' * (server.MAX_BODY_BYTES + 1)).status_code == 413


def test_cache_metadata_changes(client):
    a = client.post('/api/review', json={'diff': VULN, 'intern': 'alice', 'title': 'first'}).json()
    b = client.post('/api/review', json={'diff': VULN, 'intern': 'bob', 'title': 'second'}).json()
    assert a['id'] != b['id'] and b['intern'] == 'bob' and b['title'] == 'second' and not b['cached']


def test_expired_session_reverts_to_samples(client):
    r = client.post('/api/review', json={'diff': VULN})
    assert r.status_code == 200
    session = next(iter(server.sessions.active.values()))
    session.touched -= 7200
    assert client.get('/api/reviews/' + r.json()['id']).status_code == 404


def test_live_requires_operator_enable_and_consent(client, monkeypatch):
    from app.core import pipeline
    real = pipeline.review_pr
    observed = []
    def wrapped(*args, **kwargs):
        observed.append(kwargs['force_mock'])
        kwargs['force_mock'] = True
        return real(*args, **kwargs)
    monkeypatch.setattr(pipeline, 'review_pr', wrapped)
    monkeypatch.setenv('GROQ_API_KEY', 'synthetic-test')
    assert client.get('/api/health').json()['mode'] == 'mock'
    client.post('/api/review', json={'diff': VULN, 'title': 'one', 'consent_live': True})
    monkeypatch.setenv('CODEVERITY_ENABLE_LIVE', '1')
    client.post('/api/review', json={'diff': VULN, 'title': 'two'})
    client.post('/api/review', json={'diff': VULN, 'title': 'three', 'consent_live': True})
    assert observed[-3:] == [True, True, False]


@pytest.mark.parametrize('url', ['https://evil.example/github.com/a/b/pull/1', 'https://github.com/a/b/pull/1/extra', 'http://github.com/a/b/pull/1'])
def test_strict_pr_url(url):
    with pytest.raises(server.GitHubError):
        server.parse_pr_url(url)


def test_private_repo_rejected_before_diff(monkeypatch):
    from app.core import github
    class Response:
        status_code = 200
        def raise_for_status(self): pass
        def json(self): return {'base': {'repo': {'private': True}}}
    calls = []
    def get(*args, **kwargs):
        calls.append(args[0]); return Response()
    monkeypatch.setattr(github.requests, 'get', get)
    with pytest.raises(github.GitHubError, match='public repositories'):
        github.fetch_pr('https://github.com/a/b/pull/1')
    assert len(calls) == 1


def test_mutually_exclusive_input(client):
    assert client.post('/api/review', json={'diff': VULN, 'sample_id': 's02-sqli-search'}).status_code == 422
