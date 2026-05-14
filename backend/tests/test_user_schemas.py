from datetime import UTC, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.users import UserCreate, UserRead


def test_user_create_accepts_valid_email():
    schema = UserCreate(email="user@example.com")

    assert schema.email == "user@example.com"


def test_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(email="not-an-email")


def test_user_read_can_validate_from_orm_like_object():
    user_id = uuid4()
    now = datetime.now(tz=UTC)
    user = type(
        "UserStub",
        (),
        {
            "id": user_id,
            "email": "user@example.com",
            "created_at": now,
            "updated_at": now,
        },
    )()

    schema = UserRead.model_validate(user)

    assert schema.id == user_id
    assert schema.email == "user@example.com"
    assert schema.created_at == now
    assert schema.updated_at == now
