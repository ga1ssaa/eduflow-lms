from collections import OrderedDict
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request


class AuthAttemptLimiter:
    """Bound credential work in one API process before it reaches password hashing."""

    def __init__(self, *, window: int = 60, capacity: int = 4096) -> None:
        self.window = window
        self.capacity = capacity
        self.entries: OrderedDict[tuple[str, str], tuple[int, float]] = OrderedDict()
        self.lock = Lock()

    def retry_after(self, scope: str, host: str, limit: int) -> int | None:
        with self.lock:
            now = monotonic()
            while self.entries:
                oldest = next(iter(self.entries.values()))[1]
                if oldest > now:
                    break
                self.entries.popitem(last=False)
            key = (scope, host)
            count, expires = self.entries.get(key, (0, now + self.window))
            if count >= limit:
                return ceil(expires - now)
            if count == 0 and len(self.entries) >= self.capacity:
                return ceil(next(iter(self.entries.values()))[1] - now)
            self.entries[key] = count + 1, expires
            return None


def _limit(request: Request, scope: str, attempts: int) -> None:
    # ASGI peer as resolved by Uvicorn's trusted-proxy configuration.
    host = request.client.host if request.client else "unknown"
    wait = request.app.state.auth_attempts.retry_after(scope, host, attempts)
    if wait is not None:
        raise HTTPException(
            429, "Too many attempts. Try again shortly.", headers={"Retry-After": str(wait)}
        )


def limit_login(request: Request) -> None:
    _limit(request, "login", 10)


def limit_registration(request: Request) -> None:
    _limit(request, "registration", 5)
