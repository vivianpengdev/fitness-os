from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.api.routes.v1 import users as users_route
from app.services.users import UserAlreadyExistsError


API_HEADERS = {"X-API-Key": "local-dev-api-key"}


class FakeUserService:
    created_user = None
    user_to_return = None
    connections_to_return = None
    duplicate = False

    def __init__(self, db):
        self.db = db

    def create_user(self, payload):
        if self.duplicate:
            raise UserAlreadyExistsError("duplicate")
        return self.created_user

    def get_user(self, user_id):
        return self.user_to_return

    def list_user_connections(self, user_id):
        return self.connections_to_return


@pytest.fixture(autouse=True)
def reset_fake_service(monkeypatch):
    FakeUserService.created_user = None
    FakeUserService.user_to_return = None
    FakeUserService.connections_to_return = None
    FakeUserService.duplicate = False
    monkeypatch.setattr(users_route, "UserService", FakeUserService)


def make_user():
    now = datetime.now(tz=UTC)
    return type(
        "UserStub",
        (),
        {
            "id": uuid4(),
            "email": "user@example.com",
            "created_at": now,
            "updated_at": now,
        },
    )()


def make_connection(user_id):
    now = datetime.now(tz=UTC)
    return type(
        "ConnectionStub",
        (),
        {
            "id": uuid4(),
            "user_id": user_id,
            "provider": "whoop",
            "provider_user_id": "whoop-user-1",
            "provider_username": "whoop-user",
            "status": "active",
            "last_synced_at": None,
            "created_at": now,
            "updated_at": now,
        },
    )()


def test_create_user_returns_created_user(client):
    user = make_user()
    FakeUserService.created_user = user

    response = client.post(
        "/api/v1/users",
        json={"email": "user@example.com"},
        headers=API_HEADERS,
    )

    assert response.status_code == 201
    assert response.json()["id"] == str(user.id)
    assert response.json()["email"] == "user@example.com"


def test_create_user_returns_conflict_for_duplicate_email(client):
    FakeUserService.duplicate = True

    response = client.post(
        "/api/v1/users",
        json={"email": "user@example.com"},
        headers=API_HEADERS,
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "User with this email already exists."}


def test_get_user_returns_user(client):
    user = make_user()
    FakeUserService.user_to_return = user

    response = client.get(f"/api/v1/users/{user.id}", headers=API_HEADERS)

    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)


def test_get_user_returns_not_found(client):
    response = client.get(
        "/api/v1/users/00000000-0000-0000-0000-000000000001",
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found."}


def test_list_user_connections_returns_connections(client):
    user = make_user()
    connection = make_connection(user.id)
    FakeUserService.connections_to_return = [connection]

    response = client.get(f"/api/v1/users/{user.id}/connections", headers=API_HEADERS)

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": str(connection.id),
            "user_id": str(user.id),
            "provider": "whoop",
            "provider_user_id": "whoop-user-1",
            "provider_username": "whoop-user",
            "status": "active",
            "last_synced_at": None,
            "created_at": connection.created_at.isoformat().replace("+00:00", "Z"),
            "updated_at": connection.updated_at.isoformat().replace("+00:00", "Z"),
        }
    ]


def test_list_user_connections_returns_not_found(client):
    response = client.get(
        "/api/v1/users/00000000-0000-0000-0000-000000000001/connections",
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found."}
