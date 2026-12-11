from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from api.database import enable_sqlite_foreign_keys, get_session
from api.main import app
from api.models import Trait
from api.schemas import TraitKind


@pytest.fixture
def session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    enable_sqlite_foreign_keys(engine)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(session: Session) -> Generator[TestClient, None, None]:
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def traits(session: Session) -> dict[str, Trait]:
    traits = {
        "well coded": Trait(
            name="bien codé", color="#1B5E20", kind=TraitKind.CHARACTER
        ),
        "dog aggressive": Trait(
            name="agressif chiens",
            color="#C62828",
            kind=TraitKind.PROBLEM,
        ),
    }
    session.add_all(traits.values())
    session.commit()
    return traits


@pytest.fixture
def existing_pair(client: TestClient) -> dict[str, object]:
    """A pair created through the API, as returned by POST /pairs."""
    response = client.post(
        "/pairs", json={"human_name": "Thanh", "dog_name": "Natto", "city": "Beynes"}
    )
    return response.json()
