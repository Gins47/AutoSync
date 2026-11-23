"""Verify local request and concurrent-request bounds."""

import asyncio
from types import SimpleNamespace

from starlette.requests import Request
from starlette.responses import Response

from provider_b.simulation import Simulator


def test_rate_limit(monkeypatch) -> None:
    monkeypatch.setattr(
        "provider_b.simulation.time", SimpleNamespace(monotonic=lambda: 100.0)
    )
    simulator = Simulator(rate=20, concurrency=5)
    request = Request(
        {"type": "http", "method": "GET", "path": "/vehicles", "headers": []}
    )

    async def call_next(request):
        return Response(status_code=200)

    async def exercise():
        responses = [await simulator(request, call_next) for _ in range(20 + 1)]
        assert [r.status_code for r in responses] == [200] * 20 + [429]
        assert responses[-1].headers["retry-after"] == "1"

    asyncio.run(exercise())


def test_concurrency_limit() -> None:
    simulator = Simulator(rate=20, concurrency=5)
    request = Request(
        {"type": "http", "method": "GET", "path": "/vehicles", "headers": []}
    )

    async def exercise():
        release = asyncio.Event()
        started = asyncio.Event()
        count = 0

        async def call_next(request):
            nonlocal count
            count += 1
            if count == 5:
                started.set()
            await release.wait()
            return Response(status_code=200)

        tasks = [asyncio.create_task(simulator(request, call_next)) for _ in range(5)]
        await started.wait()
        try:
            assert (await simulator(request, call_next)).status_code == 429
        finally:
            release.set()
            await asyncio.gather(*tasks)
        assert simulator.active_requests == 0

    asyncio.run(exercise())
