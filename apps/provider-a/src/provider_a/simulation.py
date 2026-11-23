"""Process-local provider request limits and configurable failure injection."""

import asyncio
import os
import time
from collections import deque
from collections.abc import Awaitable, Callable

from fastapi import Request
from starlette.responses import JSONResponse, Response

RequestHandler = Callable[[Request], Awaitable[Response]]


class Simulator:
    """Bound requests within one provider process."""

    def __init__(self, rate: int, concurrency: int) -> None:
        self.requests_per_second = rate
        self.max_concurrent_requests = concurrency
        self.active_requests = 0
        self.request_times: deque[float] = deque()
        self.lock = asyncio.Lock()

    async def __call__(self, request: Request, call_next: RequestHandler) -> Response:
        if request.url.path != "/vehicles":
            return await call_next(request)
        if not await self.try_acquire_request():
            return JSONResponse(
                {"detail": "Simulated provider limit exceeded"},
                status_code=429,
                headers={"Retry-After": "1"},
            )
        try:
            return await self.simulate_failure_or_respond(request, call_next)
        finally:
            await self.release_request()

    async def try_acquire_request(self) -> bool:
        async with self.lock:
            now = time.monotonic()
            # Retain only requests admitted in the preceding second.
            while self.request_times and self.request_times[0] <= now - 1:
                self.request_times.popleft()
            if (
                len(self.request_times) >= self.requests_per_second
                or self.active_requests >= self.max_concurrent_requests
            ):
                return False
            self.request_times.append(now)
            self.active_requests += 1
            return True

    async def release_request(self) -> None:
        async with self.lock:
            self.active_requests -= 1

    async def simulate_failure_or_respond(
        self, request: Request, call_next: RequestHandler
    ) -> Response:
        mode = os.getenv("MOCK_FAILURE", "").lower()
        if mode in {"429", "503"}:
            headers = {"Retry-After": "1"} if mode == "429" else {}
            return JSONResponse(
                {"detail": "Simulated provider failure"},
                status_code=int(mode),
                headers=headers,
            )
        if mode == "timeout":
            await asyncio.sleep(float(os.getenv("MOCK_TIMEOUT_SECONDS", "5")))
        return await call_next(request)
