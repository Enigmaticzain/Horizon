import time
from collections import defaultdict, deque
from fastapi import Request, HTTPException

# Small in-memory limiter for local deployments. Replace with Redis for multiple workers.
_attempts = defaultdict(deque)

class AuthRateLimiter:
    def __init__(self, limit: int = 20, window: int = 60):
        self.limit, self.window = limit, window
    def check(self, key: str) -> None:
        now = time.monotonic()
        q = _attempts[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            raise HTTPException(429, "Too many authentication attempts; try again shortly")
        q.append(now)

auth_limiter = AuthRateLimiter()
api_limiter = AuthRateLimiter(limit=120, window=60)

def client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"
