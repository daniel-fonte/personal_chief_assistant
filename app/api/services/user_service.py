from app.api.dtos.user_dto import CreateUserDto
from app.api.models.user_model import User
from app.api.repositories.user_repository import UserRepository
from app.api.services.auth_service import password_hash

class UsernameAlreadyExistsError(Exception):
    pass

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def create(self, dto: CreateUserDto) -> User:
        if self.user_repository.find_by_username(dto.username) is not None:
            raise UsernameAlreadyExistsError(dto.username)

        dto.password = password_hash.hash(dto.password)

        user = User(name=dto.name, username=dto.username, password=dto.password)
        return self.user_repository.insert(user)
