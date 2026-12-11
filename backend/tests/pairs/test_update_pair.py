from fastapi.testclient import TestClient


def test_update_pair_changes_only_the_field_sent(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{existing_pair['id']}", json={"dog_age": 9})

    assert response.status_code == 200
    expected: dict[str, object] = {**existing_pair, "dog_age": 9}
    assert response.json() == expected
    assert client.get(f"/pairs/{existing_pair['id']}").json() == expected


def test_update_pair_changes_several_fields_at_once(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    changes: dict[str, object] = {
        "city": "Versailles",
        "dog_age": 10,
        "has_vehicle": True,
    }

    response = client.patch(f"/pairs/{existing_pair['id']}", json=changes)

    assert response.status_code == 200
    assert response.json() == {**existing_pair, **changes}


def test_update_pair_clears_a_field_sent_as_null(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{existing_pair['id']}", json={"city": None})

    assert response.status_code == 200
    expected: dict[str, object] = {**existing_pair, "city": None}
    assert client.get(f"/pairs/{existing_pair['id']}").json() == expected


def test_update_pair_clears_several_fields_at_once(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    client.patch(f"/pairs/{existing_pair['id']}", json={"dog_age": 9, "notes": "calme"})

    response = client.patch(
        f"/pairs/{existing_pair['id']}", json={"dog_age": None, "notes": None}
    )

    assert response.status_code == 200
    assert response.json() == {**existing_pair, "dog_age": None, "notes": None}


def test_update_pair_can_change_and_clear_fields_in_one_request(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.patch(
        f"/pairs/{existing_pair['id']}", json={"dog_age": 9, "city": None}
    )

    assert response.status_code == 200
    assert response.json() == {**existing_pair, "dog_age": 9, "city": None}


def test_update_pair_rejects_clearing_a_required_field(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{existing_pair['id']}", json={"dog_name": None})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "dog_name"]
    assert client.get(f"/pairs/{existing_pair['id']}").json() == existing_pair


def test_update_pair_rejects_updating_unknown_field(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.patch(
        f"/pairs/{existing_pair['id']}",
        json={"dog_nale": "Google", "city": "Versailles"},
    )

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "extra_forbidden"
    assert detail["loc"] == ["body", "dog_nale"]
    assert client.get(f"/pairs/{existing_pair['id']}").json() == existing_pair


def test_update_pair_rejects_clearing_unknown_field(
    client: TestClient, existing_pair: dict[str, object]
) -> None:
    response = client.patch(f"/pairs/{existing_pair['id']}", json={"dog_nale": None})

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["type"] == "extra_forbidden"
    assert detail["loc"] == ["body", "dog_nale"]


def test_update_pair_returns_404_for_unknown_pair(
    client: TestClient,
) -> None:
    response = client.patch("/pairs/10117", json={"dog_age": 9})

    assert response.status_code == 404
    assert response.json()["detail"][0]["type"] == "not_found"
