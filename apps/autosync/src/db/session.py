"""SQLAlchemy engine and session factory for AutoSync."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.core.config import config

engine = create_engine(config.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
