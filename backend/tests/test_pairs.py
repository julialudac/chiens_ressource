from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair

FULL_PAIR: dict[str, object] = {
    "human_name": "Thanh",
    "dog_name": "Natto",
    "dog_sex": "M",
    "dog_breed": "Primitif asiatique croisé berger",
    "is_sterilized": True,
    "dog_age": 9,
}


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
    assert {(pair["human_name"], pair["dog_name"]) for pair in data} == {
        ("Thanh", "Natto"),
        ("Marc", "Tiya"),
    }


def test_create_pair_with_all_fields(client: TestClient) -> None:
    response = client.post("/pairs", json=FULL_PAIR)

    assert response.status_code == 201
    data = response.json()
    for key, value in FULL_PAIR.items():
        assert data[key] == value
    assert data["id"] is not None


def test_create_pair_with_names_only(client: TestClient) -> None:
    response = client.post("/pairs", json={"human_name": "Thanh", "dog_name": "Natto"})

    assert response.status_code == 201
    data = response.json()
    assert data["dog_sex"] is None
    assert data["dog_breed"] is None
    assert data["is_sterilized"] is None
    assert data["dog_age"] is None


def test_create_pair_rejects_unknown_dog_sex(client: TestClient) -> None:
    response = client.post("/pairs", json={**FULL_PAIR, "dog_sex": "X"})

    assert response.status_code == 422


def test_create_pair_rejects_missing_dog_name(client: TestClient) -> None:
    response = client.post("/pairs", json={"human_name": "Thanh"})

    assert response.status_code == 422
