"""Pydantic schemas cho M4 (Đợt Đồ án, chọn GVHD, hồ sơ Đồ án & phân công hướng dẫn)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Status
from app.schemas.registration import SubmitterOut


class ProjectPeriodOut(BaseModel):
    """Thông tin đợt Đồ án tốt nghiệp kèm cờ đang mở đăng ký."""

    id: int
    period_code: str
    period_name: str
    semester: int
    academic_year: str
    registration_start_at: datetime
    registration_deadline: datetime
    is_registration_open: bool


class LecturerOptionOut(BaseModel):
    """Thông tin gọn của giảng viên để sinh viên chọn GVHD đề xuất."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    lecturer_code: str
    full_name: str


class ProjectRegistrationSubmitIn(BaseModel):
    """Dữ liệu đầu vào khi sinh viên gửi đề xuất đề tài Đồ án cho 1 giảng viên."""

    model_config = ConfigDict(str_strip_whitespace=True)

    period_id: int
    proposed_lecturer_id: int
    topic_title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


class ProjectRegistrationResubmitIn(BaseModel):
    """Dữ liệu đầu vào khi sinh viên sửa và gửi lại hồ sơ Đồ án bị từ chối.

    Cho phép giữ nguyên GV cũ hoặc đổi sang `proposed_lecturer_id` mới trong hạn đăng ký.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    topic_title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    proposed_lecturer_id: int | None = None


class ProjectRegistrationOut(BaseModel):
    """Thông tin hồ sơ Đồ án trả về sau khi gửi / gửi lại / duyệt."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    period_id: int | None
    proposed_lecturer_id: int | None
    assignment_id: int | None
    topic_title: str
    description: str
    status: Status
    submitter_id: int
    submit_count: int
    submitted_at: datetime | None
    rejection_reason: str | None
    reviewed_at: datetime | None


class ProjectRegistrationListItemOut(BaseModel):
    """Dòng hồ sơ Đồ án trong danh sách (kèm thông tin đợt, sinh viên gửi và GV đề xuất)."""

    id: int
    period_id: int
    period_code: str
    period_name: str
    topic_title: str
    description: str
    status: Status
    submitter: SubmitterOut
    proposed_lecturer: LecturerOptionOut | None
    assignment_id: int | None
    submit_count: int
    submitted_at: datetime | None
    rejection_reason: str | None
    reviewed_at: datetime | None
    can_resubmit: bool


class SupervisorAssignmentOut(BaseModel):
    """Thông tin phân công GVHD (dùng để nối sang trang đặt mốc M5 và chấm điểm M6)."""

    id: int
    period_id: int
    period_code: str
    period_name: str
    student_id: int
    student_code: str
    student_name: str
    lecturer_id: int
    lecturer_code: str
    lecturer_name: str
    registration_id: int | None
    topic_title: str | None
