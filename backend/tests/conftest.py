from __future__ import annotations

import os
import re
import secrets
from dataclasses import replace
from pathlib import Path
from uuid import uuid4

os.environ.setdefault("JWT_SECRET_KEY", secrets.token_urlsafe(32))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker


def assert_disposable_test_database(database_name: str) -> None:
    """Refuse destructive test operations unless targeting an isolated test DB."""
    if not re.fullmatch(r"rachunki_test_[0-9a-f]{32}", database_name):
        raise RuntimeError(
            f"Refusing to run destructive test cleanup on non-disposable database: {database_name!r}"
        )


@pytest.fixture(scope="session")
def api_test_database():
    from alembic import command
    from alembic.config import Config

    from db.bootstrap import bootstrap
    from db.config import load_settings

    settings = replace(
        load_settings(),
        environment="test",
        database=f"rachunki_test_{uuid4().hex}",
    )
    assert_disposable_test_database(settings.database)
    bootstrap(settings)

    alembic_cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    alembic_cfg.attributes["settings"] = settings
    command.upgrade(alembic_cfg, "head")

    test_engine = settings.engine()
    test_session_factory = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    try:
        yield settings, test_session_factory
    finally:
        test_engine.dispose()
        admin_engine = settings.engine(migration=True, database="master")
        try:
            with admin_engine.connect().execution_options(
                isolation_level="AUTOCOMMIT"
            ) as connection:
                connection.exec_driver_sql(
                    f"ALTER DATABASE [{settings.database}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE"
                )
                connection.exec_driver_sql(f"DROP DATABASE [{settings.database}]")
        finally:
            admin_engine.dispose()


@pytest.fixture
def api_client(api_test_database):
    from app.core.database import set_session_factory
    from app.main import app
    from app.services.email import email_service
    from db import schema

    settings, test_session_factory = api_test_database
    assert_disposable_test_database(settings.database)

    email_service.clear()
    db = test_session_factory()
    try:
        for table in reversed(schema.metadata.sorted_tables):
            db.execute(table.delete())
        db.commit()
    finally:
        db.close()

    set_session_factory(test_session_factory)
    try:
        with TestClient(app) as client:
            client.cookies.clear()
            yield client
            client.cookies.clear()
    finally:
        set_session_factory(None)
