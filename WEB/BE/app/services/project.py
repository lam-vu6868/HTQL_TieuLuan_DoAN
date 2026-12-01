"""Nghiệp vụ M4: Đợt Đồ án, danh sách GV, gửi đề xuất Đồ án & xem phân công GVHD.

Phần chuyển trạng thái duyệt/từ chối (`approve`, `reject`) và sửa gửi lại (`resubmit`)
tái sử dụng trực tiếp từ `RegistrationService`.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models.account import Account, Lecturer, Student
from app.models.enums import RegistrationType, Role, Status
from app.models.registration import ProjectPeriod, TopicRegistration
from app.repositories.project import ProjectRepository
from app.schemas.project import (
    LecturerOptionOut,
    ProjectPeriodOut,
    ProjectRegistrationListItemOut,
    ProjectRegistrationOut,
    ProjectRegistrationSubmitIn,
    SupervisorAssignmentOut,
)
from app.schemas.registration import SubmitterOut
from app.services.base import BaseService


class ProjectService(BaseService):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db)
        self.repo = ProjectRepository(db)

    # ================= đợt Đồ án & danh sách giảng viên =================
    async def list_periods(self) -> list[ProjectPeriodOut]:
        """Lấy danh sách các đợt Đồ án tốt nghiệp kèm cờ đang mở đăng ký."""
        periods = await self.repo.list_periods()
        now = self._now()
        return [
            ProjectPeriodOut(
                id=p.id,
                period_code=p.period_code,
                period_name=p.period_name,
                semester=p.semester,
                academic_year=p.academic_year,
                registration_start_at=p.registration_start_at,
                registration_deadline=p.registration_deadline,
                is_registration_open=(p.registration_start_at <= now <= p.registration_deadline),
            )
            for p in periods
        ]

    async def list_lecturers(self) -> list[LecturerOptionOut]:
        """Lấy danh sách toàn bộ giảng viên để sinh viên chọn GVHD đề xuất."""
        lecturers = await self.repo.list_lecturers()
        return [LecturerOptionOut.model_validate(lec) for lec in lecturers]

    # ================= sinh viên gửi hồ sơ Đồ án =================
    async def submit_project(
        self, account: Account, body: ProjectRegistrationSubmitIn
    ) -> ProjectRegistrationOut:
        """Sinh viên chọn đợt + chọn giảng viên rồi gửi đề xuất đề tài Đồ án."""
        student = await self._get_student(account)
        period = await self._get_period(body.period_id)
        self._ensure_period_open(period)

        lecturer = await self.repo.get_lecturer_by_id(body.proposed_lecturer_id)
        if lecturer is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy giảng viên được đề xuất!",
                error_code=ErrorCode.LECTURER_NOT_FOUND,
            )

        if await self.repo.get_assignment_by_period_student(period.id, student.id) is not None:
            raise ExceptionService.ConflictError(
                "Bạn đã có giảng viên hướng dẫn trong đợt đồ án này!",
                error_code=ErrorCode.SUPERVISOR_ALREADY_ASSIGNED,
            )

        if await self.repo.has_active_project_registration(period.id, student.id):
            raise ExceptionService.ConflictError(
                "Bạn đã có hồ sơ Đồ án đang chờ duyệt hoặc đã duyệt trong đợt này!",
                error_code=ErrorCode.ALREADY_REGISTERED,
            )

        reg = TopicRegistration(
            registration_type=RegistrationType.PROJECT,
            topic_title=body.topic_title,
            description=body.description,
            submitter_id=student.id,
            period_id=period.id,
            proposed_lecturer_id=lecturer.id,
            status=Status.PENDING,
            submit_count=1,
            submitted_at=self._now(),
        )
        self.repo.add(reg)
        await self._commit(reg, conflict_code=ErrorCode.ALREADY_REGISTERED)
        return ProjectRegistrationOut.model_validate(reg)

    # ================= danh sách hồ sơ Đồ án =================
    async def list_registrations(
        self,
        account: Account,
        period_id: int | None = None,
        status: Status | None = None,
    ) -> list[ProjectRegistrationListItemOut]:
        """SV xem hồ sơ Đồ án của chính mình; GV xem hồ sơ Đồ án gửi tới mình."""
        if account.role == Role.STUDENT:
            student = await self._get_student(account)
            rows = await self.repo.list_registrations_for_student(
                student.id, period_id=period_id, status=status
            )
            current_student_id: int | None = student.id
        elif account.role == Role.LECTURER:
            lecturer = await self._get_lecturer(account)
            rows = await self.repo.list_registrations_for_lecturer(
                lecturer.id, period_id=period_id, status=status
            )
            current_student_id = None
        else:
            raise ExceptionService.ForbiddenError(
                "Vai trò không hỗ trợ xem danh sách hồ sơ Đồ án!",
                error_code=ErrorCode.FORBIDDEN,
            )

        now = self._now()
        return [
            ProjectRegistrationListItemOut(
                id=reg.id,
                period_id=period.id,
                period_code=period.period_code,
                period_name=period.period_name,
                topic_title=reg.topic_title,
                description=reg.description,
                status=reg.status,
                submitter=SubmitterOut(
                    student_id=stu.id,
                    student_code=stu.student_code,
                    full_name=stu.full_name,
                ),
                proposed_lecturer=(
                    LecturerOptionOut.model_validate(lec) if lec else None
                ),
                assignment_id=reg.assignment_id,
                submit_count=reg.submit_count,
                submitted_at=reg.submitted_at,
                rejection_reason=reg.rejection_reason,
                reviewed_at=reg.reviewed_at,
                can_resubmit=(
                    current_student_id is not None
                    and reg.status == Status.REJECTED
                    and reg.submitter_id == current_student_id
                    and period.registration_start_at <= now <= period.registration_deadline
                ),
            )
            for reg, period, stu, lec in rows
        ]

    # ================= danh sách phân công GVHD =================
    async def list_assignments(
        self, account: Account, period_id: int | None = None
    ) -> list[SupervisorAssignmentOut]:
        """Xem phân công GVHD theo quyền (SV xem của mình, GV xem SV mình hướng dẫn, Quản lý xem tất cả)."""
        student_id: int | None = None
        lecturer_id: int | None = None
        if account.role == Role.STUDENT:
            student_id = (await self._get_student(account)).id
        elif account.role == Role.LECTURER:
            lecturer_id = (await self._get_lecturer(account)).id

        rows = await self.repo.list_assignments(
            student_id=student_id, lecturer_id=lecturer_id, period_id=period_id
        )
        return [
            SupervisorAssignmentOut(
                id=asg.id,
                period_id=period.id,
                period_code=period.period_code,
                period_name=period.period_name,
                student_id=stu.id,
                student_code=stu.student_code,
                student_name=stu.full_name,
                lecturer_id=lec.id,
                lecturer_code=lec.lecturer_code,
                lecturer_name=lec.full_name,
                registration_id=reg.id if reg else None,
                topic_title=reg.topic_title if reg else None,
            )
            for asg, period, stu, lec, reg in rows
        ]

    # ================= hàm nội bộ =================
    def _ensure_period_open(self, period: ProjectPeriod) -> None:
        """Kiểm tra thời điểm hiện tại có nằm trong thời gian mở đăng ký của đợt không."""
        now = self._now()
        if now < period.registration_start_at or now > period.registration_deadline:
            raise ExceptionService.BadRequestError(
                "Hiện không trong thời gian đăng ký của đợt đồ án này!",
                error_code=ErrorCode.REGISTRATION_CLOSED,
            )

    async def _get_period(self, period_id: int) -> ProjectPeriod:
        """Lấy đợt Đồ án theo ID, ném 404 PERIOD_NOT_FOUND nếu không tồn tại."""
        period = await self.repo.get_period(period_id)
        if period is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy đợt đồ án!",
                error_code=ErrorCode.PERIOD_NOT_FOUND,
            )
        return period

    async def _get_student(self, account: Account) -> Student:
        """Lấy hồ sơ sinh viên từ account đang đăng nhập."""
        student = await self.repo.get_student_by_account(account.id)
        if student is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải sinh viên!",
                error_code=ErrorCode.NOT_STUDENT,
            )
        return student

    async def _get_lecturer(self, account: Account) -> Lecturer:
        """Lấy hồ sơ giảng viên từ account đang đăng nhập."""
        lecturer = await self.repo.get_lecturer_by_account(account.id)
        if lecturer is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải giảng viên!",
                error_code=ErrorCode.NOT_LECTURER,
            )
        return lecturer
