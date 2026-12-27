from fastapi.testclient import TestClient

SLOTS: list[dict[str, str]] = [
    {"day": "wednesday", "period": "afternoon"},
    {"day": "saturday", "period": "morning"},
]


def _as_set(slots: list[dict[str, str]]) -> set[tuple[str, str]]:
    return {(slot["day"], slot["period"]) for slot in slots}


def test_create_pair_with_availabilities(client: TestClient) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": SLOTS,
    }

    response = client.post("/pairs", json=payload)

    assert response.status_code == 201
    assert _as_set(response.json()["availabilities"]) == _as_set(SLOTS)
    saved = client.get(f"/pairs/{response.json()['id']}").json()
    assert _as_set(saved["availabilities"]) == _as_set(SLOTS)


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
