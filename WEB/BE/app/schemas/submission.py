from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    registration_id: int
    milestone_id: int | None
    submitted_by_id: int
    original_filename: str
    submitted_at: datetime
    is_late: bool
    feedback: str | None
    feedback_at: datetime | None


class SubmissionSlot(BaseModel):
    """Một 'ô nộp': Tiểu luận có 1 ô, Đồ án có mỗi mốc một ô."""
    milestone_id: int | None
    milestone_name: str
    sequence_no: int
    is_final: bool
    deadline: datetime | None
    is_overdue: bool                 # quá hạn mà chưa nộp
    submission: SubmissionOut | None