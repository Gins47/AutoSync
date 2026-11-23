from fastapi import FastAPI

from provider_a.api.routes.vehicles import router
from provider_a.simulation import Simulator

app = FastAPI(title="provider-a")
app.middleware("http")(Simulator(rate=50, concurrency=10))
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
