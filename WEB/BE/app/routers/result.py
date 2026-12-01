"""Router M6: Nhận xét bài nộp, chấm điểm, ngưỡng đạt, công bố điểm & thống kê."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security.permission import require_role
from app.models import Account, Role
from app.models.enums import RegistrationType
from app.schemas.response import AppResponse
from app.schemas.result import (
    MyResultOut,
    PendingPublicationOut,
    RegistrationGradingOut,
    ScopesOut,
    ScoreSubmitIn,
    StatisticsOut,
    SubmissionFeedbackIn,
    ResultSubmissionOut,
    ThresholdUpdateIn,
)
from app.services.result import ResultService

router = APIRouter(prefix="/results", tags=["results"])


def get_result_service(db: AsyncSession = Depends(get_db)) -> ResultService:
    """Dependency khởi tạo ResultService gắn với AsyncSession của request hiện tại."""
    return ResultService(db)


# ==================== #1: Xem bài nộp của 1 hồ sơ ====================
@router.get("/submissions", response_model=AppResponse[list[ResultSubmissionOut]])
async def list_submissions(
    registration_id: int = Query(..., description="ID hồ sơ cần xem danh sách bài nộp"),
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: ResultService = Depends(get_result_service),
):
    """Lấy danh sách bài nộp của 1 hồ sơ (kèm người nộp, mốc và nhận xét GV)."""
    data = await service.list_submissions(account, registration_id)
    return AppResponse(data=data)


# ==================== #2: GV nhận xét bài nộp ====================
@router.put("/submissions/{submission_id}/feedback", response_model=AppResponse[ResultSubmissionOut])
async def give_feedback(
    submission_id: int,
    body: SubmissionFeedbackIn,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: ResultService = Depends(get_result_service),
):
    """Giảng viên phụ trách lớp (Tiểu luận) hoặc GVHD (Đồ án) lưu/sửa nhận xét bài nộp."""
    data = await service.give_feedback(account, submission_id, body.feedback)
    return AppResponse(message="Lưu nhận xét thành công", data=data)


# ==================== #3: Xem bảng điểm 1 hồ sơ ====================
@router.get("/registrations/{registration_id}", response_model=AppResponse[RegistrationGradingOut])
async def get_registration_grading(
    registration_id: int,
    account: Account = Depends(require_role(Role.LECTURER, Role.MANAGER)),
    service: ResultService = Depends(get_result_service),
):
    """Xem bảng điểm hiện tại của tất cả sinh viên trong 1 hồ sơ đã duyệt."""
    data = await service.get_registration_grading(account, registration_id)
    return AppResponse(data=data)


# ==================== #4: GV nhập / sửa điểm ====================
@router.put("/registrations/{registration_id}/scores", response_model=AppResponse[RegistrationGradingOut])
async def submit_scores(
    registration_id: int,
    body: ScoreSubmitIn,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: ResultService = Depends(get_result_service),
):
    """GV nhập hoặc cập nhật điểm (hỗ trợ chấm chung SHARED, chấm riêng INDIVIDUAL và Đồ án)."""
    data = await service.submit_scores(account, registration_id, body)
    return AppResponse(message="Lưu điểm thành công", data=data)


# ==================== #5: GVHD chỉnh ngưỡng đạt Đồ án ====================
@router.patch("/registrations/{registration_id}/threshold", response_model=AppResponse[RegistrationGradingOut])
async def update_project_threshold(
    registration_id: int,
    body: ThresholdUpdateIn,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: ResultService = Depends(get_result_service),
):
    """GVHD chỉnh ngưỡng đạt (mặc định 4.00) cho hồ sơ Đồ án trước khi công bố điểm."""
    data = await service.update_project_threshold(account, registration_id, body.pass_threshold)
    return AppResponse(message="Cập nhật ngưỡng đạt thành công", data=data)


# ==================== #6: Quản lý xem danh sách chờ công bố ====================
@router.get("/pending-publication", response_model=AppResponse[list[PendingPublicationOut]])
async def list_pending_publication(
    _: Account = Depends(require_role(Role.MANAGER)),
    service: ResultService = Depends(get_result_service),
):
    """Quản lý xem các hồ sơ đã nhập đủ điểm cho mọi thành viên nhưng chưa công bố."""
    data = await service.list_pending_publication()
    return AppResponse(data=data)


# ==================== #7: Quản lý công bố điểm 1 hồ sơ ====================
@router.post("/registrations/{registration_id}/publish", response_model=AppResponse[RegistrationGradingOut])
async def publish_results(
    registration_id: int,
    account: Account = Depends(require_role(Role.MANAGER)),
    service: ResultService = Depends(get_result_service),
):
    """Quản lý công bố điểm cho toàn bộ thành viên của 1 hồ sơ trong 1 giao dịch."""
    data = await service.publish_results(account, registration_id)
    return AppResponse(message="Công bố điểm thành công", data=data)


# ==================== #8: Sinh viên xem điểm đã công bố của mình ====================
@router.get("/me", response_model=AppResponse[list[MyResultOut]])
async def list_my_results(
    account: Account = Depends(require_role(Role.STUDENT)),
    service: ResultService = Depends(get_result_service),
):
    """Sinh viên xem các dòng điểm đã được Quản lý công bố (PUBLISHED) của chính mình."""
    data = await service.list_my_results(account)
    return AppResponse(data=data)


# ==================== #9: Danh sách lớp & đợt cho dropdown thống kê ====================
@router.get("/scopes", response_model=AppResponse[ScopesOut])
async def list_scopes(
    account: Account = Depends(require_role(Role.MANAGER, Role.LECTURER)),
    service: ResultService = Depends(get_result_service),
):
    """Lấy danh sách lớp học phần và đợt Đồ án để hiển thị bộ lọc thống kê."""
    data = await service.list_scopes(account)
    return AppResponse(data=data)


# ==================== #10: Thống kê SV đạt / không đạt / chưa chấm ====================
@router.get("/statistics", response_model=AppResponse[StatisticsOut])
async def get_statistics(
    registration_type: RegistrationType = Query(..., description="ESSAY hoặc PROJECT"),
    scope_id: int = Query(..., description="section_id nếu ESSAY, period_id nếu PROJECT"),
    account: Account = Depends(require_role(Role.MANAGER, Role.LECTURER)),
    service: ResultService = Depends(get_result_service),
):
    """Thống kê số lượng sinh viên đạt, không đạt, chưa chấm và tỷ lệ đạt theo lớp hoặc đợt."""
    data = await service.get_statistics(account, registration_type, scope_id)
    return AppResponse(data=data)
