from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Role


class TokenPayload(BaseModel):
    sub: str | None = None       # email
    data: int | None = None      # account id
    # Không cần khai báo exp / iat — Pydantic mặc định bỏ qua extra field,
    # còn PyJWT đã validate exp rồi.


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: Role
    full_name: str | None = None


class AuthData(BaseModel):
    """`data` của AppResponse cho cả /auth/login và /auth/refresh (cùng một hình dạng)."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int  # giây
    account: AccountOut