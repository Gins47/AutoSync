import uvicorn
from src.core.config import config


if __name__ == "__main__":
    uvicorn.run("src.main:app", host="127.0.0.1", port=config.port, reload=True)
