"""Verify the maintained public demo using a single synthetic, session-local review."""
import http.cookiejar
import json
import time
import urllib.error
import urllib.request

BASE = "https://codeverity-ai.onrender.com"
PAGES = "https://brajesh31-dev.github.io/CodeVerity-AI/"
def client():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def fetch(opener, path, payload=None, expected=200):
    headers = {"User-Agent":"CodeVerity-release-smoke/1.0"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        headers.update({"Content-Type":"application/json","Origin":BASE})
    req = urllib.request.Request(BASE + path, data=data, headers=headers)
    try:
        response = opener.open(req, timeout=90)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        assert response.status == expected, (path,response.status)
        return response.read(), response.headers

a, b = client(), client()
for attempt in range(12):
    try:
        health = json.loads(fetch(a,"/api/health")[0])
        assert health["status"] == "ok" and health["mode"] == "mock", health
        assert b"https://codeverity-ai.onrender.com/sitemap.xml" in fetch(a,"/robots.txt")[0]
        assert b'urlset' in fetch(a,"/sitemap.xml")[0]
        break
    except Exception:
        if attempt == 11:
            raise
        time.sleep(15)
for route in ("/","/queue","/how"):
    body,_ = fetch(a,route)
    assert b"CodeVerity AI" in body and b"Brajesh Kumar" in body
assert b"<svg" in fetch(a,"/favicon.svg")[0]
assert len(json.loads(fetch(a,"/api/samples")[0])) == 10
schema=json.loads(fetch(a,"/openapi.json")[0])
assert schema["info"]["title"] == "CodeVerity AI API"
diff = "diff --git a/smoke_demo.py b/smoke_demo.py\nnew file mode 100644\n--- /dev/null\n+++ b/smoke_demo.py\n@@ -0,0 +1,2 @@\n+def add(a, b):\n+    return a + b\n"
created = False
try:
    body,headers = fetch(a,"/api/review",{"diff":diff,"title":"Synthetic release verification","intern":"release-smoke","consent_live":False})
    created = True
    review=json.loads(body)
    rid=review["id"]
    cookie=headers.get("Set-Cookie","").lower()
    assert all(x in cookie for x in ("secure","httponly","samesite=strict","path=/api")), cookie
    assert headers.get("Cache-Control") == "no-store"
    fetch(a,"/api/reviews/"+rid)
    fetch(b,"/api/reviews/"+rid,expected=404)
    assert all(q["id"] != rid for q in json.loads(fetch(b,"/api/queue")[0]))
finally:
    if created:
        fetch(a,"/api/reset",{})
with urllib.request.urlopen(PAGES,timeout=60) as response:
    assert b"CodeVerity AI" in response.read()
print("Public application, API, secure session isolation, SEO and showcase checks passed.")
