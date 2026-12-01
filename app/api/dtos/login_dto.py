from pydantic import BaseModel, Field, ConfigDict

class LoginRequestDTO(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    username: str = Field(strict=True, min_length=5)
    password: str = Field(strict=True, min_length=1, max_length=128)


class TokenResponseDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Token lifetime in seconds")
