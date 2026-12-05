"""Shared SQLAlchemy metadata for AutoSync models and migrations."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
