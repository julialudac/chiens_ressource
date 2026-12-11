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
    "dog_size": "medium",
    "phone_number": "",
    "city": "Beynes",
    "has_vehicle": True,
    "informal_address": True,
    "met_on": "2022-10-29",
    "meeting_context": "Thanh bah c'est mon père. Natto est un chien venant de Roumanie qu'on a ramené, mon père le promène parfois",
    "notes": "Natto est très bien codé et recadre bien les chiens harceleurs. Quand il s'agit d'un recadrage dans une dynamique de groupe, ne pas compter dessus il veut sa tranquillité.",
}

REQUIRED_FIELDS = {"human_name", "dog_name"}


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
    for field in FULL_PAIR.keys() - REQUIRED_FIELDS:
        assert data[field] is None


def test_create_pair_rejects_unknown_dog_sex(client: TestClient) -> None:
    response = client.post("/pairs", json={**FULL_PAIR, "dog_sex": "X"})

    assert response.status_code == 422


def test_create_pair_rejects_missing_dog_name(client: TestClient) -> None:
    response = client.post("/pairs", json={"human_name": "Thanh"})

    assert response.status_code == 422


def test_create_pair_rejects_invalid_meeting_date(client: TestClient) -> None:
    response = client.post("/pairs", json={**FULL_PAIR, "met_on": "2026-13-45"})

    assert response.status_code == 422


def test_create_pair_rejects_unknown_dog_size(client: TestClient) -> None:
    response = client.post("/pairs", json={**FULL_PAIR, "dog_size": "honda"})

    assert response.status_code == 422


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
