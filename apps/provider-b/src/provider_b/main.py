from fastapi import FastAPI

app = FastAPI(title="provider-b")


@app.get("/health")
def health():
    return {"status": "ok"}
