from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class AuthService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)
        self.db = db

    def register(self, email: str, password: str) -> User:
        normalized = email.strip().lower()
        if self.users.by_email(normalized):
            raise EmailAlreadyRegistered

        user = User(email=normalized, password_hash=hash_password(password), role="user")
        try:
            self.users.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except IntegrityError as exc:
            self.db.rollback()
            # The pre-check is only an optimization; the unique DB index is the
            # authority when two registrations race.
            if self.users.by_email(normalized):
                raise EmailAlreadyRegistered from exc
            raise

    def login(self, email: str, password: str) -> tuple[str, User]:
        user = self.users.by_email(email.strip().lower())
        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentials
        return create_access_token(str(user.id), user.role), user
