from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    phone: str = Field(min_length=6, max_length=20)
    password: str = Field(min_length=4, max_length=100)
    name: str | None = Field(default=None, max_length=120)


class LoginRequest(BaseModel):
    phone: str = Field(min_length=6, max_length=20)
    password: str = Field(min_length=4, max_length=100)


class SendResetCodeRequest(BaseModel):
    phone: str = Field(min_length=6, max_length=20)


class ResetPasswordRequest(BaseModel):
    phone: str = Field(min_length=6, max_length=20)
    code: str = Field(min_length=6, max_length=6)
    new_password: str = Field(min_length=4, max_length=100)
