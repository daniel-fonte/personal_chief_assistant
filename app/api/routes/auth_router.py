from fastapi import APIRouter, HTTPException, status

from app.api.deps import AuthServiceDep
from app.api.dtos.login_dto import LoginRequestDTO, TokenResponseDTO
from app.api.services.auth_service import InvalidCredentialsError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponseDTO)
def auth_login(payload: LoginRequestDTO, auth_service: AuthServiceDep):
    try:
        return auth_service.login(payload)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
