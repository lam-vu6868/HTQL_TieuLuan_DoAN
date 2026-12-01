"""Repository cho M4 (Đăng ký Đồ án tốt nghiệp, duyệt đề tài & phân công GVHD).

Chỉ truy cập dữ liệu bằng SQLAlchemy 2.0 Async, không chứa quy tắc nghiệp vụ
và không ném AppException — mọi kiểm tra quyền/trạng thái nằm ở ProjectService
và RegistrationService.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Lecturer, Student
from app.models.enums import RegistrationType, Status
from app.models.registration import (
    ProjectPeriod, SupervisorAssignment, TopicRegistration,
)

ACTIVE_STATUSES = (Status.PENDING, Status.APPROVED)


class ProjectRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ================= tài khoản & giảng viên =================
    async def get_student_by_account(self, account_id: int) -> Student | None:
        """Tìm hồ sơ sinh viên theo account_id đang đăng nhập."""
        return await self.db.scalar(
            select(Student).where(Student.account_id == account_id)
        )

    async def get_lecturer_by_account(self, account_id: int) -> Lecturer | None:
        """Tìm hồ sơ giảng viên theo account_id đang đăng nhập."""
        return await self.db.scalar(
            select(Lecturer).where(Lecturer.account_id == account_id)
        )

    async def get_lecturer_by_id(self, lecturer_id: int) -> Lecturer | None:
        """Lấy thông tin giảng viên theo lecturer.id (kiểm tra GV được SV chọn)."""
        return await self.db.get(Lecturer, lecturer_id)

    async def list_lecturers(self) -> list[Lecturer]:
        """Lấy toàn bộ danh sách giảng viên để sinh viên chọn GVHD khi đăng ký Đồ án."""
        stmt = select(Lecturer).order_by(Lecturer.lecturer_code.asc())
        return list((await self.db.scalars(stmt)).all())

    # ================= đợt Đồ án =================
    async def list_periods(self) -> list[ProjectPeriod]:
        """Lấy danh sách các đợt Đồ án tốt nghiệp (mới nhất trước)."""
        stmt = select(ProjectPeriod).order_by(
            ProjectPeriod.academic_year.desc(),
            ProjectPeriod.semester.desc(),
            ProjectPeriod.period_code.asc(),
        )
        return list((await self.db.scalars(stmt)).all())

    async def get_period(self, period_id: int) -> ProjectPeriod | None:
        """Lấy thông tin 1 đợt Đồ án theo ID."""
        return await self.db.get(ProjectPeriod, period_id)

    # ================= hồ sơ Đồ án & phân công GVHD =================
    async def has_active_project_registration(
        self, period_id: int, student_id: int
    ) -> bool:
        """Kiểm tra sinh viên đã có hồ sơ Đồ án PENDING/APPROVED trong đợt này hay chưa."""
        found = await self.db.scalar(
            select(TopicRegistration.id)
            .where(
                TopicRegistration.registration_type == RegistrationType.PROJECT,
                TopicRegistration.period_id == period_id,
                TopicRegistration.submitter_id == student_id,
                TopicRegistration.status.in_(ACTIVE_STATUSES),
            )
            .limit(1)
        )
        return found is not None

    async def get_assignment_by_period_student(
        self, period_id: int, student_id: int
    ) -> SupervisorAssignment | None:
        """Kiểm tra sinh viên đã có phân công GVHD trong đợt Đồ án này chưa."""
        return await self.db.scalar(
            select(SupervisorAssignment).where(
                SupervisorAssignment.period_id == period_id,
                SupervisorAssignment.student_id == student_id,
            )
        )

    async def list_registrations_for_student(
        self,
        student_id: int,
        period_id: int | None = None,
        status: Status | None = None,
    ) -> list[tuple[TopicRegistration, ProjectPeriod, Student, Lecturer | None]]:
        """Lấy danh sách hồ sơ Đồ án của chính sinh viên đang đăng nhập."""
        stmt = (
            select(TopicRegistration, ProjectPeriod, Student, Lecturer)
            .join(ProjectPeriod, ProjectPeriod.id == TopicRegistration.period_id)
            .join(Student, Student.id == TopicRegistration.submitter_id)
            .outerjoin(Lecturer, Lecturer.id == TopicRegistration.proposed_lecturer_id)
            .where(
                TopicRegistration.registration_type == RegistrationType.PROJECT,
                TopicRegistration.submitter_id == student_id,
            )
        )
        if period_id is not None:
            stmt = stmt.where(TopicRegistration.period_id == period_id)
        if status is not None:
            stmt = stmt.where(TopicRegistration.status == status)
        stmt = stmt.order_by(TopicRegistration.id.desc())
        return list((await self.db.execute(stmt)).all())

    async def list_registrations_for_lecturer(
        self,
        lecturer_id: int,
        period_id: int | None = None,
        status: Status | None = None,
    ) -> list[tuple[TopicRegistration, ProjectPeriod, Student, Lecturer | None]]:
        """Lấy danh sách hồ sơ Đồ án mà sinh viên gửi đề xuất tới giảng viên này."""
        stmt = (
            select(TopicRegistration, ProjectPeriod, Student, Lecturer)
            .join(ProjectPeriod, ProjectPeriod.id == TopicRegistration.period_id)
            .join(Student, Student.id == TopicRegistration.submitter_id)
            .outerjoin(Lecturer, Lecturer.id == TopicRegistration.proposed_lecturer_id)
            .where(
                TopicRegistration.registration_type == RegistrationType.PROJECT,
                TopicRegistration.proposed_lecturer_id == lecturer_id,
            )
        )
        if period_id is not None:
            stmt = stmt.where(TopicRegistration.period_id == period_id)
        if status is not None:
            stmt = stmt.where(TopicRegistration.status == status)
        stmt = stmt.order_by(TopicRegistration.id.desc())
        return list((await self.db.execute(stmt)).all())

    async def list_assignments(
        self,
        *,
        student_id: int | None = None,
        lecturer_id: int | None = None,
        period_id: int | None = None,
    ) -> list[tuple[SupervisorAssignment, ProjectPeriod, Student, Lecturer, TopicRegistration | None]]:
        """Lấy danh sách phân công GVHD kèm đợt, SV, GVHD và hồ sơ Đồ án đã duyệt."""
        stmt = (
            select(SupervisorAssignment, ProjectPeriod, Student, Lecturer, TopicRegistration)
            .join(ProjectPeriod, ProjectPeriod.id == SupervisorAssignment.period_id)
            .join(Student, Student.id == SupervisorAssignment.student_id)
            .join(Lecturer, Lecturer.id == SupervisorAssignment.lecturer_id)
            .outerjoin(
                TopicRegistration,
                TopicRegistration.assignment_id == SupervisorAssignment.id,
            )
        )
        if student_id is not None:
            stmt = stmt.where(SupervisorAssignment.student_id == student_id)
        if lecturer_id is not None:
            stmt = stmt.where(SupervisorAssignment.lecturer_id == lecturer_id)
        if period_id is not None:
            stmt = stmt.where(SupervisorAssignment.period_id == period_id)
        stmt = stmt.order_by(SupervisorAssignment.id.desc())
        return list((await self.db.execute(stmt)).all())

    # ================= ghi thuần =================
    def add(self, obj) -> None:
        """Đưa bản ghi mới vào session chờ flush/commit."""
        self.db.add(obj)
