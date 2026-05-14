from uuid import uuid4

import pytest

from app.models import User
from app.schemas.users import UserCreate
from app.services.users import UserAlreadyExistsError, UserService


class FakeUserRepository:
    def __init__(self, existing_user=None):
        self.existing_user = existing_user
        self.connections = []
        self.created_email = None
        self.user_id = uuid4()

    def get(self, user_id):
        if self.existing_user and self.existing_user.id == user_id:
            return self.existing_user
        return None

    def get_by_email(self, email):
        if self.existing_user and self.existing_user.email == email:
            return self.existing_user
        return None

    def create(self, *, email):
        self.created_email = email
        return User(id=self.user_id, email=email)

    def list_connections(self, user_id):
        return self.connections


class FakeSession:
    def __init__(self):
        self.committed = False

    def commit(self):
        self.committed = True


def test_create_user_normalizes_email_and_commits(monkeypatch):
    session = FakeSession()
    repository = FakeUserRepository()
    service = UserService(session)
    service.repository = repository

    user = service.create_user(UserCreate(email="USER@EXAMPLE.COM"))

    assert user.email == "user@example.com"
    assert repository.created_email == "user@example.com"
    assert session.committed is True


def test_create_user_rejects_duplicate_email(monkeypatch):
    existing_user = User(id=uuid4(), email="user@example.com")
    session = FakeSession()
    service = UserService(session)
    service.repository = FakeUserRepository(existing_user=existing_user)

    with pytest.raises(UserAlreadyExistsError):
        service.create_user(UserCreate(email="user@example.com"))

    assert session.committed is False


def test_list_user_connections_returns_none_when_user_does_not_exist():
    session = FakeSession()
    service = UserService(session)
    service.repository = FakeUserRepository()

    assert service.list_user_connections(uuid4()) is None


def test_list_user_connections_returns_connections_when_user_exists():
    existing_user = User(id=uuid4(), email="user@example.com")
    repository = FakeUserRepository(existing_user=existing_user)
    repository.connections = ["connection"]
    service = UserService(FakeSession())
    service.repository = repository

    assert service.list_user_connections(existing_user.id) == ["connection"]
