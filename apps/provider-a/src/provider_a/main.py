from fastapi import FastAPI

app = FastAPI(title="provider-a")


@app.get("/health")
def health():
    return {"status": "ok"}
