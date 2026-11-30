from sqlalchemy.ext.asyncio import AsyncSession

from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models.account import Account, Course, CourseSection, Lecturer, Student
from app.models.enums import Role
from app.repositories.section import SectionRepository
from app.schemas.section import SectionConfigUpdate, SectionOut
from app.services.base import BaseService


class SectionService(BaseService):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db)
        self.repo = SectionRepository(db)

    # ---------- #1 ----------
    async def list_for_user(self, account: Account) -> list[SectionOut]:
        if account.role == Role.STUDENT:
            student = await self._get_student(account)
            rows = await self.repo.list_for_student(student.id)
        elif account.role == Role.LECTURER:
            lecturer = await self._get_lecturer(account)
            rows = await self.repo.list_for_lecturer(lecturer.id)
        else:
            raise ExceptionService.ForbiddenError(
                "Vai trò không hỗ trợ xem danh sách lớp!",
                error_code=ErrorCode.FORBIDDEN,
            )
        return [self._build_section_out(s, c, l) for s, c, l in rows]

    # ---------- #2 (endpoint ưu tiên cắt) ----------
    async def update_config(
        self, account: Account, section_id: int, data: SectionConfigUpdate
    ) -> SectionOut:
        lecturer = await self._get_lecturer(account)
        detail = await self.repo.get_section_detail(section_id)
        if detail is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy lớp học phần!",
                error_code=ErrorCode.SECTION_NOT_FOUND,
            )
        section, course, course_lecturer = detail

        if section.lecturer_id != lecturer.id:
            raise ExceptionService.ForbiddenError(
                "Bạn không phụ trách lớp học phần này!",
                error_code=ErrorCode.NOT_SECTION_LECTURER,
            )

        if data.registration_start_at is not None:
            section.registration_start_at = data.registration_start_at
        if data.registration_deadline is not None:
            section.registration_deadline = data.registration_deadline
        if data.submission_deadline is not None:
            section.submission_deadline = data.submission_deadline
        if data.min_members is not None:
            section.min_members = data.min_members
        if data.max_members is not None:
            section.max_members = data.max_members

        if section.min_members > section.max_members:
            raise ExceptionService.BadRequestError(
                "min_members phải nhỏ hơn hoặc bằng max_members!",
                error_code=ErrorCode.INVALID_CONFIG,
            )
        if (
            section.registration_start_at
            and section.registration_deadline
            and section.registration_start_at >= section.registration_deadline
        ):
            raise ExceptionService.BadRequestError(
                "registration_start_at phải trước registration_deadline!",
                error_code=ErrorCode.INVALID_CONFIG,
            )

        await self._commit(section)
        return self._build_section_out(section, course, course_lecturer)

    # ---------- helper ----------
    def _build_section_out(
        self, section: CourseSection, course: Course, lecturer: Lecturer
    ) -> SectionOut:
        now = self._now()
        is_open = True
        if section.registration_start_at and now < section.registration_start_at:
            is_open = False
        if section.registration_deadline and now > section.registration_deadline:
            is_open = False
        return SectionOut(
            id=section.id,
            section_code=section.section_code,
            course_name=course.course_name,
            lecturer_name=lecturer.full_name,
            semester=section.semester,
            academic_year=section.academic_year,
            registration_start_at=section.registration_start_at,
            registration_deadline=section.registration_deadline,
            submission_deadline=section.submission_deadline,
            min_members=section.min_members,
            max_members=section.max_members,
            grading_mode=section.grading_mode,
            is_registration_open=is_open,
        )

    async def _get_student(self, account: Account) -> Student:
        student = await self.repo.get_student_by_account(account.id)
        if student is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải sinh viên!",
                error_code=ErrorCode.NOT_STUDENT,
            )
        return student

    async def _get_lecturer(self, account: Account) -> Lecturer:
        lecturer = await self.repo.get_lecturer_by_account(account.id)
        if lecturer is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải giảng viên!",
                error_code=ErrorCode.NOT_LECTURER,
            )
        return lecturer