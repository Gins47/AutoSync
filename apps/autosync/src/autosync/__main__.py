import uvicorn
from autosync.core.config import config


if __name__ == "__main__":
    uvicorn.run("autosync.main:app", host="127.0.0.1", port=config.port, reload=True)
