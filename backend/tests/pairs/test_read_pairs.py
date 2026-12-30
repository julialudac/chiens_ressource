from fastapi.testclient import TestClient
from sqlmodel import Session

from api.models import Pair
from tests.helpers import as_set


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
    assert as_set(data, "human_name", "dog_name") == {
        ("Thanh", "Natto"),
        ("Marc", "Tiya"),
    }


def test_read_pair_returns_the_pair(client: TestClient) -> None:
    created = client.post(
        "/pairs", json={"human_name": "Thanh", "dog_name": "Natto"}
    ).json()

    response = client.get(f"/pairs/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_read_pair_returns_404_for_unknown_pair(client: TestClient) -> None:
    response = client.get("/pairs/10117")

    assert response.status_code == 404
    detail = response.json()["detail"][0]
    assert detail["type"] == "not_found"
    assert detail["loc"] == ["path", "pair_id"]
