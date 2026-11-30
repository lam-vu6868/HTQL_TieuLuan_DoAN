from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import GradingMode


class SectionOut(BaseModel):
    id: int
    section_code: str
    course_name: str
    lecturer_name: str
    semester: int
    academic_year: str
    registration_start_at: datetime | None
    registration_deadline: datetime | None
    submission_deadline: datetime | None
    min_members: int
    max_members: int
    grading_mode: GradingMode
    is_registration_open: bool   # service tự tính từ start/deadline


class SectionConfigUpdate(BaseModel):
    """Partial update: field nào gửi khác null mới đổi.
    Không hỗ trợ xóa deadline (gửi null = bỏ qua).
    """
    model_config = ConfigDict(str_strip_whitespace=True)

    registration_start_at: datetime | None = None
    registration_deadline: datetime | None = None
    submission_deadline: datetime | None = None
    min_members: int | None = Field(None, ge=1)
    max_members: int | None = Field(None, ge=1)

    @model_validator(mode="after")
    def _check_local(self):
        # Chỉ validate được khi cả 2 field cùng có mặt.
        # Service sẽ validate lại sau khi merge với giá trị hiện tại của DB.
        if self.min_members is not None and self.max_members is not None:
            if self.min_members > self.max_members:
                raise ValueError("min_members phải nhỏ hơn hoặc bằng max_members")
        if self.registration_start_at and self.registration_deadline:
            if self.registration_start_at >= self.registration_deadline:
                raise ValueError("registration_start_at phải trước registration_deadline")
        return self