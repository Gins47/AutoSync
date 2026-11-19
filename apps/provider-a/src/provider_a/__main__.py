import uvicorn
from provider_a.core.config import config


if __name__ == "__main__":
    uvicorn.run("provider_a.main:app", host="127.0.0.1", port=config.port, reload=True)
