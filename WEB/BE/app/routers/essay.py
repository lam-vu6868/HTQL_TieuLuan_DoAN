from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security.permission import require_role
from app.models import Account, Role
from app.models.enums import Status
from app.schemas.group import CandidateOut, GroupCreate, GroupOut, MemberAdd
from app.schemas.registration import (
    RegistrationListItem, RegistrationOut, RegistrationResubmit,
    RegistrationReview, RegistrationSubmit,
)
from app.schemas.response import AppResponse
from app.schemas.section import SectionConfigUpdate, SectionOut
from app.services.group import GroupService
from app.services.registration import RegistrationService
from app.services.section import SectionService

router = APIRouter(prefix="/essay", tags=["essay"])


# ---------- dependency factories ----------
def get_section_service(db: AsyncSession = Depends(get_db)) -> SectionService:
    return SectionService(db)


def get_group_service(db: AsyncSession = Depends(get_db)) -> GroupService:
    return GroupService(db)


def get_registration_service(db: AsyncSession = Depends(get_db)) -> RegistrationService:
    return RegistrationService(db)


# ==================== #1 ====================
@router.get("/sections", response_model=AppResponse[list[SectionOut]])
async def list_sections(
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER)),
    service: SectionService = Depends(get_section_service),
):
    data = await service.list_for_user(account)
    return AppResponse(data=data)


# ==================== #2 (ưu tiên cắt) ====================
@router.put("/sections/{section_id}/config", response_model=AppResponse[SectionOut])
async def update_section_config(
    section_id: int,
    body: SectionConfigUpdate,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: SectionService = Depends(get_section_service),
):
    data = await service.update_config(account, section_id, body)
    return AppResponse(message="Cập nhật cấu hình lớp thành công", data=data)


# ==================== #3 ====================
@router.post("/groups", response_model=AppResponse[GroupOut])
async def create_group(
    body: GroupCreate,
    account: Account = Depends(require_role(Role.STUDENT)),
    service: GroupService = Depends(get_group_service),
):
    data = await service.create_group(account.id, body)
    return AppResponse(message="Tạo nhóm thành công", data=data)


# ==================== #4 ====================
@router.get("/groups/me", response_model=AppResponse[GroupOut | None])
async def get_my_group(
    section_id: int = Query(..., description="Lớp cần xem nhóm"),
    account: Account = Depends(require_role(Role.STUDENT)),
    service: GroupService = Depends(get_group_service),
):
    data = await service.get_my_group(account.id, section_id)
    return AppResponse(data=data)


# ==================== #5 ====================
@router.post("/groups/{group_id}/members", response_model=AppResponse[GroupOut])
async def add_member(
    group_id: int,
    body: MemberAdd,
    account: Account = Depends(require_role(Role.STUDENT)),
    service: GroupService = Depends(get_group_service),
):
    data = await service.add_member(account.id, group_id, body.student_code)
    return AppResponse(message="Thêm thành viên thành công", data=data)


# ==================== #6 ====================
@router.post("/registrations", response_model=AppResponse[RegistrationOut])
async def submit_registration(
    body: RegistrationSubmit,
    account: Account = Depends(require_role(Role.STUDENT)),
    service: RegistrationService = Depends(get_registration_service),
):
    reg = await service.submit_essay(
        account, body.section_id, body.topic_title, body.description
    )
    return AppResponse(
        message="Gửi hồ sơ thành công",
        data=RegistrationOut.model_validate(reg),
    )


# ==================== #7 ====================
@router.put("/registrations/{registration_id}", response_model=AppResponse[RegistrationOut])
async def resubmit_registration(
    registration_id: int,
    body: RegistrationResubmit,
    account: Account = Depends(require_role(Role.STUDENT)),
    service: RegistrationService = Depends(get_registration_service),
):
    reg = await service.resubmit(
        account, registration_id, body.topic_title, body.description
    )
    return AppResponse(
        message="Gửi lại hồ sơ thành công",
        data=RegistrationOut.model_validate(reg),
    )


# ==================== #8 ====================
@router.get("/registrations", response_model=AppResponse[list[RegistrationListItem]])
async def list_registrations(
    section_id: int | None = Query(None, description="Lọc theo lớp"),
    status: Status | None = Query(None, description="Lọc theo trạng thái"),
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER)),
    service: RegistrationService = Depends(get_registration_service),
):
    data = await service.list_registrations(account, section_id, status)
    return AppResponse(data=data)


# ==================== #9 ====================
@router.post(
    "/registrations/{registration_id}/review",
    response_model=AppResponse[RegistrationOut],
)
async def review_registration(
    registration_id: int,
    body: RegistrationReview,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: RegistrationService = Depends(get_registration_service),
):
    if body.decision == "APPROVED":
        reg = await service.approve(account, registration_id)
        msg = "Đã duyệt hồ sơ"
    else:
        reg = await service.reject(account, registration_id, body.reason)
        msg = "Đã từ chối hồ sơ"
    return AppResponse(message=msg, data=RegistrationOut.model_validate(reg))