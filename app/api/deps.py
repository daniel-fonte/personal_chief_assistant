from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.api.models.user_model import User
from app.api.providers.database_provider import DatabaseProvider
from app.api.repositories.user_repository import UserRepository
from app.api.services.user_service import UserService
from app.api.services.auth_service import AuthService, InvalidTokenError

def get_session():
    """Open one database session per request and close it afterwards."""
    with Session(DatabaseProvider().connection) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

def get_user_service(session: SessionDep) -> UserService:
    return UserService(UserRepository(session))

def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(UserRepository(session))

UserServiceDep = Annotated[UserService, Depends(get_user_service)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    auth_service: AuthServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    """Resolve the authenticated user from the `Authorization: Bearer <token>` header."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não autenticado.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized

    try:
        return auth_service.get_user_from_token(credentials.credentials)
    except InvalidTokenError as exc:
        raise unauthorized from exc

CurrentUserDep = Annotated[User, Depends(get_current_user)]
