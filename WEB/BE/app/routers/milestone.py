"""Router M5: Quản lý mốc nộp tiến độ & kế hoạch thời gian Đồ án tốt nghiệp."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security.permission import require_role
from app.models import Account, Role
from app.schemas.milestone import MilestoneCreateIn, MilestoneOut, MilestoneUpdateIn
from app.schemas.response import AppResponse
from app.services.milestone import MilestoneService

router = APIRouter(prefix="/milestones", tags=["milestones"])


def get_milestone_service(db: AsyncSession = Depends(get_db)) -> MilestoneService:
    """Dependency khởi tạo MilestoneService gắn với AsyncSession của request hiện tại."""
    return MilestoneService(db)


# ==================== #1: Xem danh sách mốc nộp ====================
@router.get("", response_model=AppResponse[list[MilestoneOut]])
async def list_milestones(
    assignment_id: int | None = Query(
        None, description="Lọc theo ID phân công GVHD (bỏ trống để lấy toàn bộ mốc của mình)"
    ),
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: MilestoneService = Depends(get_milestone_service),
):
    """Lấy danh sách mốc nộp kèm trạng thái đã nộp / quá hạn theo quyền của người dùng."""
    data = await service.list_milestones(account, assignment_id)
    return AppResponse(data=data)


# ==================== #2: GVHD tạo mốc nộp mới ====================
@router.post("", response_model=AppResponse[MilestoneOut])
async def create_milestone(
    body: MilestoneCreateIn,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: MilestoneService = Depends(get_milestone_service),
):
    """Giảng viên hướng dẫn tạo một mốc nộp mới cho sinh viên mình phụ trách."""
    data = await service.create_milestone(account, body)
    return AppResponse(message="Tạo mốc nộp thành công", data=data)


# ==================== #3: GVHD cập nhật mốc nộp ====================
@router.put("/{milestone_id}", response_model=AppResponse[MilestoneOut])
async def update_milestone(
    milestone_id: int,
    body: MilestoneUpdateIn,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: MilestoneService = Depends(get_milestone_service),
):
    """Giảng viên hướng dẫn sửa tên mốc, thứ tự, hạn nộp hoặc cờ mốc cuối."""
    data = await service.update_milestone(account, milestone_id, body)
    return AppResponse(message="Cập nhật mốc nộp thành công", data=data)


# ==================== #4: GVHD xóa mốc nộp ====================
@router.delete("/{milestone_id}", response_model=AppResponse[None])
async def delete_milestone(
    milestone_id: int,
    account: Account = Depends(require_role(Role.LECTURER)),
    service: MilestoneService = Depends(get_milestone_service),
):
    """Giảng viên hướng dẫn xóa mốc nộp (chặn nếu mốc đã có sinh viên nộp bài)."""
    await service.delete_milestone(account, milestone_id)
    return AppResponse(message="Xóa mốc nộp thành công")
