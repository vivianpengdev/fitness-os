def test_protected_route_rejects_missing_api_key(client):
    response = client.get("/api/v1/users/00000000-0000-0000-0000-000000000001")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or missing API key."}


def test_protected_route_rejects_invalid_api_key(client):
    response = client.get(
        "/api/v1/users/00000000-0000-0000-0000-000000000001",
        headers={"X-API-Key": "wrong"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or missing API key."}
