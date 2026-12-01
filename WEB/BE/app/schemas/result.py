"""Pydantic schemas cho M6 (Nhận xét bài nộp, chấm điểm, công bố điểm & thống kê)."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import GradingMode, PublishStatus, RegistrationType


# ================= bài nộp & nhận xét =================
class SubmissionFeedbackIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    feedback: str = Field(min_length=1, max_length=2000)


class ResultSubmissionOut(BaseModel):
    """Thông tin bài nộp trả cho FE (không lộ đường dẫn file nội bộ trên server)."""

    id: int
    registration_id: int
    milestone_id: int | None
    milestone_name: str | None
    sequence_no: int | None
    submitted_by_id: int
    submitted_by_code: str
    submitted_by_name: str
    original_filename: str
    submitted_at: datetime
    is_late: bool
    feedback: str | None
    feedback_by_id: int | None
    feedback_by_name: str | None
    feedback_at: datetime | None


# ================= chấm điểm & ngưỡng đạt =================
class StudentScoreItemIn(BaseModel):
    student_id: int
    score: Decimal = Field(ge=Decimal("0"), le=Decimal("10"))


class ScoreSubmitIn(BaseModel):
    """Input nhập điểm linh hoạt cho cả chấm chung (shared_score) và chấm riêng (scores)."""

    shared_score: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("10"))
    scores: list[StudentScoreItemIn] | None = None

    @model_validator(mode="after")
    def _validate_mode(self):
        has_shared = self.shared_score is not None
        has_list = bool(self.scores)
        if has_shared == has_list:
            raise ValueError("Chỉ truyền đúng 1 trong 2: `shared_score` (chấm chung/Đồ án) hoặc `scores` (chấm riêng)")
        return self


class ThresholdUpdateIn(BaseModel):
    pass_threshold: Decimal = Field(ge=Decimal("0"), le=Decimal("10"))


class StudentResultOut(BaseModel):
    student_id: int
    student_code: str
    full_name: str
    score: Decimal | None
    is_passed: bool | None
    publish_status: PublishStatus | None
    entered_at: datetime | None
    published_at: datetime | None


class RegistrationGradingOut(BaseModel):
    """Bảng điểm tổng quan của 1 hồ sơ đã duyệt (dùng cho màn hình GV chấm & Quản lý xem)."""

    registration_id: int
    registration_type: RegistrationType
    topic_title: str
    grading_mode: GradingMode | None  # None nếu là Đồ án
    pass_threshold: Decimal
    is_published: bool                # True khi mọi thành viên đã PUBLISHED
    can_publish: bool                 # True khi đủ điểm mọi thành viên và chưa PUBLISHED hết
    students: list[StudentResultOut]


# ================= công bố & sinh viên xem điểm =================
class PendingPublicationOut(BaseModel):
    registration_id: int
    registration_type: RegistrationType
    topic_title: str
    scope_code: str
    scope_name: str
    group_name: str | None
    student_count: int
    pass_threshold: Decimal


class MyResultOut(BaseModel):
    """Điểm đã công bố của chính sinh viên đang đăng nhập."""

    registration_id: int
    registration_type: RegistrationType
    topic_title: str
    scope_code: str
    scope_name: str
    score: Decimal
    pass_threshold: Decimal
    is_passed: bool
    published_at: datetime | None


# ================= dropdown phạm vi & thống kê =================
class ScopeItemOut(BaseModel):
    id: int
    registration_type: RegistrationType
    code: str
    name: str
    semester: int
    academic_year: str


class ScopesOut(BaseModel):
    sections: list[ScopeItemOut]
    periods: list[ScopeItemOut]


class StatisticsOut(BaseModel):
    registration_type: RegistrationType
    scope_id: int
    scope_code: str
    scope_name: str
    passed: int
    failed: int
    ungraded: int
    total: int
    pass_rate: float
