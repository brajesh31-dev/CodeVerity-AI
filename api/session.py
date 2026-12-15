"""Bounded, process-local anonymous demo sessions. Not account authentication."""
from __future__ import annotations

import os
import secrets
import threading
import time
from dataclasses import dataclass, field

from fastapi import HTTPException, Request, Response

from app.core.pipeline import Store, preload_samples

COOKIE = "codeverity_session"
TTL = 3600
MAX_SESSIONS = 32
MAX_USER_REVIEWS = 15

@dataclass
class Session:
    store: Store = field(default_factory=lambda: Store(None))
    diffs: dict[str, str] = field(default_factory=dict)
    cache: dict[str, tuple[float, str]] = field(default_factory=dict)
    lock: threading.RLock = field(default_factory=threading.RLock)
    touched: float = field(default_factory=time.monotonic)
    cookie_id: str = field(default_factory=lambda: secrets.token_urlsafe(32), repr=False)

    def __post_init__(self):
        preload_samples(self.store)

class Sessions:
    def __init__(self):
        self.lock = threading.Lock()
        self.active: dict[str, Session] = {}
        self.samples = Session()

    def get(self, request: Request, response: Response | None = None) -> Session:
        now = time.monotonic()
        with self.lock:
            for key, session in list(self.active.items()):
                if now - session.touched > TTL and session.lock.acquire(blocking=False):
                    try:
                        del self.active[key]
                    finally:
                        session.lock.release()
            lookup_id = request.cookies.get(COOKIE, "")
            session = self.active.get(lookup_id)
            if session is not None:
                session.touched = now
                if response is not None:
                    self._cookie(request, response, session)
                return session
            if response is None:
                return self.samples
            if len(self.active) >= MAX_SESSIONS:
                raise HTTPException(503, "Demo session capacity reached. Try again later.")
            session = Session()
            self.active[session.cookie_id] = session
            self._cookie(request, response, session)
            return session

    @staticmethod
    def _cookie(request, response, session: Session):
        # The incoming cookie selects a session; only the server-issued ID is serialized.
        response.set_cookie(COOKIE, session.cookie_id, httponly=True, samesite="strict", path="/api", max_age=TTL,
                            secure=request.url.scheme == "https" or os.getenv("CODEVERITY_SECURE_COOKIE") == "1")
