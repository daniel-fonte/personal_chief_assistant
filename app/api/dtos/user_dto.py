from pydantic import BaseModel, ConfigDict, Field

class CreateUserDto(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
        
    name: str = Field(strict=True, min_length=5)
    username: str = Field(strict=True, min_length=5)
    password: str = Field(strict=True, min_length=1, max_length=128)


class UserResponseDto(BaseModel):
    """Public view of a user: never exposes the password hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    username: str