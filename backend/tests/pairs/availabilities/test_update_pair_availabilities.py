import pytest
from fastapi.testclient import TestClient


def _as_set(slots: list[dict[str, str]]) -> set[tuple[str, str]]:
    return {(slot["day"], slot["period"]) for slot in slots}


@pytest.fixture
def available_pair(client: TestClient) -> dict[str, object]:
    """A pair available on Wednesday afternoons."""
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "availabilities": [{"day": "wednesday", "period": "afternoon"}],
    }
    return client.post("/pairs", json=payload).json()


def test_update_pair_replaces_its_availabilities(
    client: TestClient, available_pair: dict[str, object]
) -> None:
    new_slots = [{"day": "sunday", "period": "evening"}]

    response = client.patch(
        f"/pairs/{available_pair['id']}", json={"availabilities": new_slots}
    )

    assert response.status_code == 200
    assert _as_set(response.json()["availabilities"]) == _as_set(new_slots)
    saved = client.get(f"/pairs/{available_pair['id']}").json()
    assert _as_set(saved["availabilities"]) == _as_set(new_slots)


def test_update_pair_keeps_a_slot_sent_again(
    client: TestClient, available_pair: dict[str, object]
) -> None:
    slots = [
        {"day": "wednesday", "period": "afternoon"},
        {"day": "sunday", "period": "evening"},
    ]

    response = client.patch(
        f"/pairs/{available_pair['id']}", json={"availabilities": slots}
    )

    assert response.status_code == 200
    assert _as_set(response.json()["availabilities"]) == _as_set(slots)


def test_update_pair_removes_all_availabilities_with_an_empty_list(
    client: TestClient, available_pair: dict[str, object]
) -> None:
    response = client.patch(
        f"/pairs/{available_pair['id']}", json={"availabilities": []}
    )

    assert response.status_code == 200
    assert response.json()["availabilities"] == []


def test_update_pair_keeps_availabilities_when_they_are_not_sent(
    client: TestClient, available_pair: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{available_pair['id']}", json={"dog_age": 9})

    assert response.json()["availabilities"] == available_pair["availabilities"]


def test_update_pair_rejects_null_availabilities(
    client: TestClient, available_pair: dict[str, object]
) -> None:
    response = client.patch(
        f"/pairs/{available_pair['id']}", json={"availabilities": None}
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "availabilities"]
