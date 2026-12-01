import os
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.api.dtos.login_dto import LoginRequestDTO, TokenResponseDTO
from app.api.models.user_model import User
from app.api.repositories.user_repository import UserRepository

password_hash = PasswordHash.recommended()

# Hash used when the username does not exist, so a failed login takes the
# same time whether or not the user exists (prevents user enumeration).
_DUMMY_HASH = password_hash.hash("dummy-password-for-timing")


class InvalidCredentialsError(Exception):
    pass


class InvalidTokenError(Exception):
    pass


def _jwt_settings() -> tuple[str, str, int]:
    secret = os.getenv("JWT_SECRET_KEY")
    if not secret:
        raise RuntimeError("Missing required environment variable: JWT_SECRET_KEY")

    algorithm = os.getenv("JWT_ALGORITHM", "HS256")

    try:
        expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))
    except ValueError as exc:
        raise RuntimeError("JWT_EXPIRE_MINUTES must be a valid integer") from exc

    return secret, algorithm, expire_minutes


class AuthService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def login(self, dto: LoginRequestDTO) -> TokenResponseDTO:
        user = self.user_repository.find_by_username(dto.username)

        if user is None:
            password_hash.verify(dto.password, _DUMMY_HASH)
            raise InvalidCredentialsError()

        if not password_hash.verify(dto.password, user.password):
            raise InvalidCredentialsError()

        return self._issue_token(user)

    def get_user_from_token(self, token: str) -> User:
        secret, algorithm, _ = _jwt_settings()

        try:
            payload = jwt.decode(
                token,
                secret,
                algorithms=[algorithm],
                options={"require": ["sub", "exp", "iat"]},
            )
            user_id = int(payload["sub"])
        except (jwt.PyJWTError, ValueError) as exc:
            raise InvalidTokenError() from exc

        user = self.user_repository.find_by_id(user_id)
        if user is None:
            raise InvalidTokenError()

        return user

    def _issue_token(self, user: User) -> TokenResponseDTO:
        secret, algorithm, expire_minutes = _jwt_settings()
        now = datetime.now(timezone.utc)

        payload = {
            "sub": str(user.id),
            "username": user.username,
            "iat": now,
            "exp": now + timedelta(minutes=expire_minutes),
        }

        token = jwt.encode(payload, secret, algorithm=algorithm)
        return TokenResponseDTO(access_token=token, expires_in=expire_minutes * 60)
