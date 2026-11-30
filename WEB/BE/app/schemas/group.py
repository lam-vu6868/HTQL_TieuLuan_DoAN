from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Status


class GroupCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    section_id: int
    group_name: str = Field(min_length=1, max_length=100)


class MemberAdd(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    student_code: str = Field(min_length=1, max_length=30)


class MemberOut(BaseModel):
    student_id: int
    student_code: str
    full_name: str
    is_leader: bool


class GroupOut(BaseModel):
    id: int
    section_id: int
    group_name: str
    members: list[MemberOut]
    max_members: int
    registration_status: Status | None  # hồ sơ mới nhất của nhóm, chưa có thì None
    can_edit_members: bool              # False khi hồ sơ đang PENDING/APPROVED


class CandidateOut(BaseModel):
    student_id: int
    student_code: str
    full_name: str
    addable: bool
    reason: str | None  # lý do không thêm được, addable=True thì None