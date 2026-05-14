from uuid import UUID

from sqlalchemy.orm import Session

from app.models import User, UserConnection
from app.repositories.users import UserRepository
from app.schemas.users import UserCreate


class UserAlreadyExistsError(ValueError):
    pass


class UserService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = UserRepository(db)

    def get_user(self, user_id: UUID) -> User | None:
        return self.repository.get(user_id)

    def list_user_connections(self, user_id: UUID) -> list[UserConnection] | None:
        if not self.repository.get(user_id):
            return None
        return self.repository.list_connections(user_id)

    def create_user(self, user_create: UserCreate) -> User:
        email = str(user_create.email).lower()
        existing_user = self.repository.get_by_email(email)
        if existing_user:
            raise UserAlreadyExistsError(f"User with email {email} already exists.")

        user = self.repository.create(email=email)
        self.db.commit()
        return user
