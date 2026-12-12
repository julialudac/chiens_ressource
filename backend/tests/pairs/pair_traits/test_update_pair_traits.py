import pytest
from fastapi.testclient import TestClient

from api.models import Trait


@pytest.fixture
def pair_with_trait(client: TestClient, traits: dict[str, Trait]) -> dict[str, object]:
    """A pair created with the "well coded" trait and a note."""
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [{"trait_id": traits["well coded"].id, "note": "recadre bien"}],
    }
    return client.post("/pairs", json=payload).json()


def test_update_pair_replaces_all_its_traits(
    client: TestClient, pair_with_trait: dict[str, object], traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "traits": [{"trait_id": traits["dog aggressive"].id, "note": "au contact"}]
    }

    response = client.patch(f"/pairs/{pair_with_trait['id']}", json=payload)

    assert response.status_code == 200
    returned_traits = response.json()["traits"]
    assert [(trait["name"], trait["note"]) for trait in returned_traits] == [
        ("agressif chiens", "au contact")
    ]
    saved = client.get(f"/pairs/{pair_with_trait['id']}").json()
    assert saved["traits"] == returned_traits


def test_update_pair_changes_the_note_of_a_kept_trait(
    client: TestClient, pair_with_trait: dict[str, object], traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "traits": [
            {
                "trait_id": traits["well coded"].id,
                "note": "mais peu intéressé par les interactions",
            }
        ]
    }

    response = client.patch(f"/pairs/{pair_with_trait['id']}", json=payload)

    assert response.status_code == 200
    assert [(trait["name"], trait["note"]) for trait in response.json()["traits"]] == [
        ("bien codé", "mais peu intéressé par les interactions")
    ]


def test_update_pair_removes_all_traits_with_an_empty_list(
    client: TestClient, pair_with_trait: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{pair_with_trait['id']}", json={"traits": []})

    assert response.status_code == 200
    assert response.json()["traits"] == []


def test_update_pair_keeps_traits_when_they_are_not_sent(
    client: TestClient, pair_with_trait: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{pair_with_trait['id']}", json={"dog_age": 9})

    assert response.status_code == 200
    assert response.json()["traits"] == pair_with_trait["traits"]


def test_update_pair_rejects_null_traits(
    client: TestClient, pair_with_trait: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{pair_with_trait['id']}", json={"traits": None})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "traits"]


def test_update_pair_rejects_unknown_trait_and_changes_nothing(
    client: TestClient, pair_with_trait: dict[str, object]
) -> None:
    payload: dict[str, object] = {"dog_age": 9, "traits": [{"trait_id": 10117}]}

    response = client.patch(f"/pairs/{pair_with_trait['id']}", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "invalid_traits"
    assert client.get(f"/pairs/{pair_with_trait['id']}").json() == pair_with_trait


def test_update_pair_rejects_duplicate_trait(
    client: TestClient, pair_with_trait: dict[str, object], traits: dict[str, Trait]
) -> None:
    trait_id = traits["well coded"].id
    payload: dict[str, object] = {
        "traits": [{"trait_id": trait_id}, {"trait_id": trait_id}]
    }

    response = client.patch(f"/pairs/{pair_with_trait['id']}", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "invalid_traits"
