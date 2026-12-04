from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair


def test_create_pair(client: TestClient) -> None:
    response = client.post("/pairs", json={"human_name": "Thanh", "dog_name": "Natto"})

    assert response.status_code == 201
    data = response.json()
    assert data["human_name"] == "Thanh"
    assert data["dog_name"] == "Natto"
    assert data["id"] is not None


def test_list_pairs_returns_empty_list_when_no_pairs(client: TestClient) -> None:
    response = client.get("/pairs")

    assert response.status_code == 200
    assert response.json() == []


def test_list_pairs_returns_all_pairs(client: TestClient, session: Session) -> None:
    session.add(Pair(human_name="Thanh", dog_name="Natto"))
    session.add(Pair(human_name="Marc", dog_name="Tiya"))
    session.commit()

    response = client.get("/pairs")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert {pair["human_name"] for pair in data} == {"Thanh", "Marc"}
    assert {pair["dog_name"] for pair in data} == {"Natto", "Tiya"}
