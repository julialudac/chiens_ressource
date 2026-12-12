from fastapi.testclient import TestClient
from sqlmodel import Session, select

from api.models import PairTrait, Trait


def test_delete_pair_removes_the_pair_and_returns_204_without_body(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.delete(f"/pairs/{existing_pair['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/pairs/{existing_pair['id']}").status_code == 404
    assert client.get("/pairs").json() == []


def test_delete_pair_removes_its_trait_links_but_keeps_the_traits(
    client: TestClient, session: Session, traits: dict[str, Trait]
) -> None:
    payload: dict[str, object] = {
        "human_name": "Thanh",
        "dog_name": "Natto",
        "traits": [{"trait_id": traits["well coded"].id, "note": "recadre bien"}],
    }
    created = client.post(
        "/pairs",
        json=payload,
    ).json()

    response = client.delete(f"/pairs/{created['id']}")

    assert response.status_code == 204
    assert session.exec(select(PairTrait)).all() == []
    assert len(client.get("/traits").json()) == len(traits)


def test_delete_pair_returns_404_for_unknown_pair(client: TestClient) -> None:
    response = client.delete("/pairs/10117")

    assert response.status_code == 404
    assert response.json()["detail"][0]["type"] == "not_found"
