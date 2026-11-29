from fastapi import APIRouter, Cookie, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security.jwt_service import get_current_account
from app.models import Account, Role
from app.schemas.auth import AccountOut, AuthData, LoginRequest
from app.schemas.response import AppResponse
from app.services.auth import AuthService
from app.core.security.permission import require_role

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE = "refresh_token"
COOKIE_PATH = "/auth"  # cookie chỉ được gửi kèm các request /auth/*


def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db)


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=raw_token,
        max_age=settings.REFRESH_EXPIRE_DAYS * 24 * 3600,
        httponly=True,
        secure=settings.COOKIE_SECURE,  # False khi dev http, True khi có HTTPS
        samesite="lax",
        path=COOKIE_PATH,
    )


@router.post("/login", response_model=AppResponse[AuthData])
async def login(
    body: LoginRequest,
    response: Response,
    service: AuthService = Depends(get_auth_service),
):
    auth_data, refresh_raw = await service.login(body.email, body.password)
    _set_refresh_cookie(response, refresh_raw)
    return AppResponse(message="Đăng nhập thành công", data=auth_data)


@router.post("/refresh", response_model=AppResponse[AuthData])
async def refresh(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    service: AuthService = Depends(get_auth_service),
):
    auth_data, refresh_raw = await service.refresh(refresh_token)
    _set_refresh_cookie(response, refresh_raw)
    return AppResponse(message="Làm mới token thành công", data=auth_data)


@router.post("/logout", response_model=AppResponse[None])
async def logout(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    service: AuthService = Depends(get_auth_service),
):
    await service.logout(refresh_token)
    response.delete_cookie(key=REFRESH_COOKIE, path=COOKIE_PATH)
    return AppResponse(message="Đã đăng xuất")


@router.get("/me", response_model=AppResponse[AccountOut])
async def me(account: Account = Depends(get_current_account)):
    return AppResponse(data=AccountOut.model_validate(account))

@router.get("/_test/admin")
def test_admin(acc = Depends(require_role(Role.MANAGER))):
    return {"ok": True, "role": acc}

@router.get("/_test/staff")
def test_staff(acc = Depends(require_role(Role.MANAGER, Role.LECTURER))):
    return {"ok": True, "role": acc}