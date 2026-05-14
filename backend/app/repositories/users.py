from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, UserConnection


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, user_id: UUID) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def list_connections(self, user_id: UUID) -> list[UserConnection]:
        return list(
            self.db.scalars(
                select(UserConnection)
                .where(UserConnection.user_id == user_id)
                .order_by(UserConnection.provider)
            )
        )

    def create(self, *, email: str) -> User:
        user = User(email=email)
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)
        return user
