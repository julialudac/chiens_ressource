from fastapi.testclient import TestClient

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


def test_create_pair_rejects_unknown_field(client: TestClient) -> None:
    response = client.post(
        "/pairs", json={"human_name": "Thanh", "dog_name": "Natto", "dog_agee": 9}
    )

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "extra_forbidden"
    assert detail["loc"] == ["body", "dog_agee"]
    assert client.get("/pairs").json() == []
