from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=5)
    username: str = Field(min_length=5)
    password: str = Field(min_length=1, max_length=128)