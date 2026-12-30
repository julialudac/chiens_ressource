from fastapi.testclient import TestClient

from tests.helpers import as_set

SLOTS: list[dict[str, str]] = [
    {"day": "wednesday", "period": "afternoon"},
    {"day": "saturday", "period": "morning"},
]


def test_create_pair_with_availabilities(client: TestClient) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": SLOTS,
    }

    response = client.post("/pairs", json=payload)

    assert response.status_code == 201
    assert as_set(response.json()["availabilities"], "day", "period") == as_set(
        SLOTS, "day", "period"
    )
    saved = client.get(f"/pairs/{response.json()['id']}").json()
    assert as_set(saved["availabilities"], "day", "period") == as_set(
        SLOTS, "day", "period"
    )


def test_create_pair_without_availabilities(client: TestClient) -> None:
    response = client.post("/pairs", json={"human_name": "Thanh", "dog_name": "Natto"})

    assert response.status_code == 201
    assert response.json()["availabilities"] == []


def test_create_pair_rejects_unknown_day(client: TestClient) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": [{"day": "funday", "period": "morning"}],
    }

    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "availabilities", 0, "day"]


def test_create_pair_rejects_duplicate_slot(client: TestClient) -> None:
    slot = {"day": "wednesday", "period": "afternoon"}
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": [slot, slot],
    }

    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "availabilities"]
    assert client.get("/pairs").json() == []


def test_create_pair_rejects_unknown_field_in_slot(client: TestClient) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": [{"day": "wednesday", "period": "afternoon", "hour": "14h"}],
    }

    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "extra_forbidden"
    assert detail["loc"] == ["body", "availabilities", 0, "hour"]
    assert client.get("/pairs").json() == []
