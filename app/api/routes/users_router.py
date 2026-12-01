from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUserDep, UserServiceDep
from app.api.dtos.user_dto import CreateUserDto, UserResponseDto
from app.api.services.user_service import UsernameAlreadyExistsError

router = APIRouter(prefix="/users", tags=["users"])

@router.post(
    "/",
    response_model=UserResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def store_user(payload: CreateUserDto, user_service: UserServiceDep):
    try:
        return user_service.create(payload)
    except UsernameAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username já está em uso.",
        ) from exc


@router.get("/me", response_model=UserResponseDto)
def read_current_user(current_user: CurrentUserDep):
    return current_user
