from sqlmodel import Session, select

from app.api.models.user_model import User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def insert(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def find_by_username(self, username: str) -> User | None:
        return self.session.exec(
            select(User).where(User.username == username)
        ).first()

    def find_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)
