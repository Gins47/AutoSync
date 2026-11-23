from fastapi import FastAPI

from provider_b.api.routes.vehicles import router
from provider_b.simulation import Simulator

app = FastAPI(title="provider-b")
app.middleware("http")(Simulator(rate=20, concurrency=5))
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
