from pydantic import BaseModel, Field


class UpdateUserRequest(BaseModel):
    phone: str = Field(min_length=6, max_length=20)
    name: str | None = Field(default=None, max_length=120)
