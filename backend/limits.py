from collections import deque
from threading import BoundedSemaphore, Lock
from time import monotonic

from fastapi import HTTPException
from starlette.responses import JSONResponse

from .safety import EMERGENCY_GUIDANCE


MAX_BODY_BYTES = 96 * 1024
MAX_HISTORY_CHARS = 12_000
BUSY = "Chat or search is busy. Please wait and try again. " + EMERGENCY_GUIDANCE


class BodyLimit:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return

        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                response = JSONResponse({"detail": "Request body is too large."}, status_code=413)
                await response(scope, receive, send)
                return
            body.extend(chunk)
            if not message.get("more_body", False):
                break

        replay = {"type": "http.request", "body": bytes(body), "more_body": False}

        async def receive_body():
            if replay:
                message = replay.copy()
                replay.clear()
                return message
            return await receive()

        await self.app(scope, receive_body, send)


class ProviderBudget:
    """Bound starts and concurrent work per process, regardless of forwarded headers."""

    def __init__(self, per_minute=30, concurrent=4):
        self.per_minute = per_minute
        self.slots = BoundedSemaphore(concurrent)
        self.starts = deque()
        self.lock = Lock()

    def __enter__(self):
        with self.lock:
            now = monotonic()
            while self.starts and self.starts[0] <= now - 60:
                self.starts.popleft()
            if len(self.starts) >= self.per_minute or not self.slots.acquire(blocking=False):
                raise HTTPException(429, BUSY, headers={"Retry-After": "60"})
            self.starts.append(now)

    def __exit__(self, *exc):
        self.slots.release()
