from fastapi import FastAPI

app = FastAPI(title="autosync")


@app.get("/health")
def health():
    return {"status": "ok"}
