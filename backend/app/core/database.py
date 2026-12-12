from __future__ import annotations

from collections.abc import Generator

from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from db import schema
from db.config import Settings, load_settings


class Base(DeclarativeBase):
    metadata = schema.metadata


_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None
_custom_session_factory: sessionmaker[Session] | None = None


def init_engine(
    settings: Settings | None = None, *, pooled: bool = True
) -> sessionmaker[Session]:
    """Configure the SQL Server engine from db.config without executing DDL."""
    global _engine, _session_factory
    dispose_engine()
    resolved_settings = settings or load_settings()
    _engine = resolved_settings.engine(pooled=pooled)
    _session_factory = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _session_factory


def dispose_engine() -> None:
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
        _engine = None
    _session_factory = None


def set_session_factory(factory: sessionmaker[Session] | None) -> None:
    """Bind an isolated session factory (used by tests to avoid touching app DBs)."""
    global _custom_session_factory
    _custom_session_factory = factory


def has_custom_session_factory() -> bool:
    return _custom_session_factory is not None


def get_session_factory() -> sessionmaker[Session]:
    if _custom_session_factory is not None:
        return _custom_session_factory
    if _session_factory is None:
        return init_engine()
    return _session_factory


def open_session() -> Session:
    return get_session_factory()()


def get_db() -> Generator[Session, None, None]:
    db = open_session()
    try:
        yield db
    finally:
        db.close()
