from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Trait
from api.schemas import TraitKind
from tests.helpers import as_set


def test_list_traits_returns_empty_list_when_no_traits(client: TestClient) -> None:
    response = client.get("/traits")

    assert response.status_code == 200
    assert response.json() == []


def test_list_traits_returns_all_traits(client: TestClient, session: Session) -> None:
    session.add_all(
        [
            Trait(name="sociable", color="#2E7D32", kind=TraitKind.CHARACTER),
            Trait(name="réactif", color="#C62828", kind=TraitKind.PROBLEM),
        ]
    )
    session.commit()

    response = client.get("/traits")

    assert response.status_code == 200
    data = response.json()
    assert as_set(data, "name", "color", "kind") == {
        ("sociable", "#2E7D32", "character"),
        ("réactif", "#C62828", "problem"),
    }
