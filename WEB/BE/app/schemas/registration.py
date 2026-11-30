from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import Status


class RegistrationSubmit(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    section_id: int
    topic_title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


class RegistrationResubmit(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    topic_title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


class RegistrationReview(BaseModel):
    """Gộp duyệt/từ chối: decision=APPROVED | REJECTED.
    reason bắt buộc khi REJECTED.
    """
    decision: Literal["APPROVED", "REJECTED"]
    reason: str | None = None

    @model_validator(mode="after")
    def _require_reason(self):
        if self.decision == "REJECTED" and not (self.reason and self.reason.strip()):
            raise ValueError("Cần nhập lý do khi từ chối")
        return self


class SubmitterOut(BaseModel):
    student_id: int
    student_code: str
    full_name: str


class RegistrationOut(BaseModel):
    """Response gọn cho #6, #7, #9 — đọc thẳng từ model."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    section_id: int | None
    group_id: int | None
    topic_title: str
    description: str
    status: Status
    submitter_id: int
    submit_count: int
    submitted_at: datetime | None
    rejection_reason: str | None
    reviewed_at: datetime | None


class RegistrationListItem(BaseModel):
    """Response cho #8 — có join group + submitter, tính can_resubmit."""
    id: int
    section_id: int | None
    group_id: int | None
    group_name: str | None
    topic_title: str
    description: str
    status: Status
    submitter: SubmitterOut
    submit_count: int
    submitted_at: datetime | None
    rejection_reason: str | None
    reviewed_at: datetime | None
    can_resubmit: bool