"""Fetch a public PR's diff, title and commit messages via the GitHub REST API."""
from __future__ import annotations

import re
from dataclasses import dataclass

import requests

from .llm_reviewer import get_secret

PR_URL_RE = re.compile(r"https://github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+)/pull/([1-9][0-9]{0,11})/?")


@dataclass
class PullRequest:
    diff: str
    title: str
    commits: list[str]
    author: str


class GitHubError(Exception):
    pass


def parse_pr_url(url: str) -> tuple[str, str, int]:
    m = PR_URL_RE.fullmatch((url or "").strip())
    if not m or m.group(2) in {".", ".."}:
        raise GitHubError("Not a valid GitHub PR URL (expected https://github.com/<owner>/<repo>/pull/<number>).")
    return m.group(1), m.group(2), int(m.group(3))


def fetch_pr(url: str, timeout: int = 20) -> PullRequest:
    owner, repo, num = parse_pr_url(url)
    base = f"https://api.github.com/repos/{owner}/{repo}/pulls/{num}"
    headers = {"X-GitHub-Api-Version": "2022-11-28", "User-Agent": "codeverity-ai"}
    if (tok := get_secret("GITHUB_TOKEN")):
        headers["Authorization"] = f"Bearer {tok}"
    try:
        meta = requests.get(base, headers={**headers, "Accept": "application/vnd.github+json"}, timeout=timeout)
        if meta.status_code == 404:
            raise GitHubError("PR not found (is the repo public?).")
        if meta.status_code in (403, 429):
            raise GitHubError("GitHub rate limit hit. Set GITHUB_TOKEN or paste the diff instead.")
        meta.raise_for_status()
        j = meta.json()
        if (j.get("base", {}).get("repo") or {}).get("private") is not False:
            raise GitHubError("Only verified public repositories are supported.")
        with requests.get(base, headers={**headers, "Accept": "application/vnd.github.v3.diff"},
                          timeout=timeout, stream=True) as diff:
            diff.raise_for_status()
            chunks = bytearray()
            for chunk in diff.iter_content(chunk_size=16384):
                chunks.extend(chunk)
                if len(chunks) > 300_000:
                    raise GitHubError("Diff too large (> 300 KB).")
        diff_text = chunks.decode("utf-8", errors="replace")
        commits = requests.get(base + "/commits?per_page=50", headers=headers, timeout=timeout)
        msgs = [c["commit"]["message"] for c in commits.json()] if commits.ok else []
    except requests.RequestException as e:
        raise GitHubError("Could not reach GitHub or read its response.") from e
    j = meta.json()
    return PullRequest(diff=diff_text, title=j.get("title", ""), commits=msgs, author=(j.get("user") or {}).get("login", ""))
