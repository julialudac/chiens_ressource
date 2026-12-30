from fastapi.testclient import TestClient

from api.models import Trait
from tests.helpers import as_set
from tests.pairs.pair_traits.notes import AGGRESSION_NOTE


def test_create_pair_with_traits_and_notes(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": traits["well coded"].id},
            {
                "trait_id": traits["dog aggressive"].id,
                "note": AGGRESSION_NOTE,
            },
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 201
    assert as_set(response.json()["traits"], "name", "note") == {
        ("bien codé", None),
        (
            "agressif chiens",
            AGGRESSION_NOTE,
        ),
    }


def test_create_pair_rejects_unknown_trait(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": 10117},
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "invalid_traits"
    assert detail["loc"] == ["body", "traits"]
    assert detail["msg"] == "Unknown trait IDs: [10117]"
    assert client.get("/pairs").json() == []


def test_create_pair_rejects_duplicate_trait(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [
            {"trait_id": traits["well coded"].id},
            {"trait_id": traits["well coded"].id},
        ],
    }
    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "invalid_traits"
    assert detail["loc"] == ["body", "traits"]
    assert detail["msg"] == "Duplicate trait IDs are not allowed."
    assert client.get("/pairs").json() == []


def test_create_pair_rejects_unknown_field_in_trait(
    client: TestClient, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [{"trait_id": traits["well coded"].id, "nots": AGGRESSION_NOTE}],
    }

    response = client.post("/pairs", json=payload)

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "extra_forbidden"
    assert detail["loc"] == ["body", "traits", 0, "nots"]
    assert client.get("/pairs").json() == []
