import sqlite3
from collections.abc import Generator

from sqlalchemy import Engine, event
from sqlmodel import Session, create_engine

DATABASE_URL = "sqlite:///./pairs.db"


def enable_sqlite_foreign_keys(engine: Engine) -> None:
    """Make SQLite enforce foreign key constraints on every new connection."""

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection: sqlite3.Connection, _: object) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()


engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
enable_sqlite_foreign_keys(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
