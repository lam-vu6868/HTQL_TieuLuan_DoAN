"""Pydantic schemas cho M5 (Đặt mốc nộp & theo dõi kế hoạch thời gian Đồ án)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MilestoneCreateIn(BaseModel):
    """Dữ liệu đầu vào khi GVHD tạo một mốc nộp mới cho phân công Đồ án."""

    model_config = ConfigDict(str_strip_whitespace=True)

    assignment_id: int
    milestone_name: str = Field(min_length=1, max_length=200)
    sequence_no: int = Field(ge=1, description="Thứ tự mốc (>= 1), duy nhất trong 1 phân công")
    deadline: datetime
    is_final: bool = False


class MilestoneUpdateIn(BaseModel):
    """Dữ liệu đầu vào khi GVHD cập nhật thông tin mốc nộp (truyền trường nào sửa trường đó)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    milestone_name: str | None = Field(default=None, min_length=1, max_length=200)
    sequence_no: int | None = Field(default=None, ge=1)
    deadline: datetime | None = None
    is_final: bool | None = None


class MilestoneOut(BaseModel):
    """Thông tin mốc nộp trả cho FE (kèm trạng thái đã nộp / quá hạn để hiển thị kế hoạch)."""

    id: int
    assignment_id: int
    milestone_name: str
    sequence_no: int
    deadline: datetime
    is_final: bool
    is_overdue: bool
    has_submission: bool
    submission_id: int | None
    submitted_at: datetime | None
    is_late: bool | None
