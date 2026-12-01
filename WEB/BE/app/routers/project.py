"""Router M4: Đợt Đồ án, chọn GVHD, đăng ký/duyệt đề tài Đồ án & phân công hướng dẫn."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security.permission import require_role
from app.models import Account, Role
from app.models.enums import Status
from app.schemas.project import (
    LecturerOptionOut,
    ProjectPeriodOut,
    ProjectRegistrationListItemOut,
    ProjectRegistrationOut,
    ProjectRegistrationResubmitIn,
    ProjectRegistrationSubmitIn,
    SupervisorAssignmentOut,
)
from app.schemas.registration import RegistrationReview
from app.schemas.response import AppResponse
from app.services.project import ProjectService
from app.services.registration import RegistrationService

router = APIRouter(prefix="/project", tags=["project"])


def get_project_service(db: AsyncSession = Depends(get_db)) -> ProjectService:
    """Dependency khởi tạo ProjectService gắn với AsyncSession của request hiện tại."""
    return ProjectService(db)


def get_registration_service(db: AsyncSession = Depends(get_db)) -> RegistrationService:
    """Dependency khởi tạo RegistrationService dùng chung cho resubmit & review Đồ án."""
    return RegistrationService(db)


# ==================== #1: Danh sách đợt Đồ án ====================
@router.get("/periods", response_model=AppResponse[list[ProjectPeriodOut]])
async def list_periods(
    _: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: ProjectService = Depends(get_project_service),
):
    """Lấy danh sách các đợt Đồ án tốt nghiệp kèm trạng thái mở đăng ký."""
    data = await service.list_periods()
    return AppResponse(data=data)


# ==================== #2: Danh sách giảng viên ====================
@router.get("/lecturers", response_model=AppResponse[list[LecturerOptionOut]])
async def list_lecturers(
    _: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: ProjectService = Depends(get_project_service),
):
    """Lấy danh sách giảng viên để sinh viên chọn GVHD khi đề xuất Đồ án."""
    data = await service.list_lecturers()
    return AppResponse(data=data)


# ==================== #3: SV gửi đề xuất đề tài Đồ án ====================
@router.post("/registrations", response_model=AppResponse[ProjectRegistrationOut])
async def submit_project_registration(
    body: ProjectRegistrationSubmitIn,
    account: Account = Depends(require_role(Role.STUDENT)),
    service: ProjectService = Depends(get_project_service),
):
    """Sinh viên gửi hồ sơ đề xuất đề tài Đồ án cho giảng viên đã chọn trong đợt đang mở."""
    data = await service.submit_project(account, body)
    return AppResponse(message="Gửi hồ sơ Đồ án thành công", data=data)


# ==================== #4: SV sửa & gửi lại hồ sơ Đồ án bị từ chối ====================
@router.put("/registrations/{registration_id}", response_model=AppResponse[ProjectRegistrationOut])
async def resubmit_project_registration(
    registration_id: int,
    body: ProjectRegistrationResubmitIn,
    account: Account = Depends(require_role(Role.STUDENT)),
    service: RegistrationService = Depends(get_registration_service),
):
    """Sinh viên sửa và gửi lại hồ sơ Đồ án bị từ chối (có thể đổi sang giảng viên khác)."""
    reg = await service.resubmit(
        account,
        registration_id,
        body.topic_title,
        body.description,
        proposed_lecturer_id=body.proposed_lecturer_id,
    )
    return AppResponse(
        message="Gửi lại hồ sơ Đồ án thành công",
        data=ProjectRegistrationOut.model_validate(reg),
    )


# ==================== #5: Danh sách hồ sơ Đồ án ====================
@router.get("/registrations", response_model=AppResponse[list[ProjectRegistrationListItemOut]])
async def list_project_registrations(
    period_id: int | None = Query(None, description="Lọc theo đợt Đồ án"),
    status: Status | None = Query(None, description="Lọc theo trạng thái hồ sơ"),
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER)),
    service: ProjectService = Depends(get_project_service),
):
    """SV xem hồ sơ Đồ án của chính mình; GV xem hồ sơ Đồ án được gửi tới mình."""
    data = await service.list_registrations(account, period_id=period_id, status=status)
    return AppResponse(data=data)


# ==================== #6: GV duyệt / từ chối hồ sơ Đồ án ====================
@router.post(
    "/registrations/{registration_id}/review",
    response_model=AppResponse[ProjectRegistrationOut],
)
async def review_project_registration(
    registration_id: int,
    body: RegistrationReview,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: RegistrationService = Depends(get_registration_service),
):
    """GV được đề xuất duyệt (tự tạo phân công GVHD) hoặc từ chối hồ sơ Đồ án kèm lý do."""
    if body.decision == "APPROVED":
        reg = await service.approve(account, registration_id)
        msg = "Đã duyệt hồ sơ Đồ án và tạo phân công GVHD"
    else:
        reg = await service.reject(account, registration_id, body.reason)
        msg = "Đã từ chối hồ sơ Đồ án"
    return AppResponse(message=msg, data=ProjectRegistrationOut.model_validate(reg))


# ==================== #7: Danh sách phân công GVHD ====================
@router.get("/assignments", response_model=AppResponse[list[SupervisorAssignmentOut]])
async def list_assignments(
    period_id: int | None = Query(None, description="Lọc theo đợt Đồ án"),
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: ProjectService = Depends(get_project_service),
):
    """Lấy danh sách phân công GVHD theo quyền (dùng để nối sang trang đặt mốc M5 & chấm điểm M6)."""
    data = await service.list_assignments(account, period_id=period_id)
    return AppResponse(data=data)
