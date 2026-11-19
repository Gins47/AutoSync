import uvicorn
from provider_b.core.config import config


if __name__ == "__main__":
    uvicorn.run("provider_b.main:app", host="127.0.0.1", port=config.port, reload=True)
