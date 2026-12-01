"""Nghiệp vụ hồ sơ đăng ký đề tài: gửi, duyệt/từ chối, sửa và gửi lại.

Dùng chung cho Tiểu luận (M3) và Đồ án (M4):
- Phần chuyển trạng thái (_decide, resubmit) và kiểm tra thời hạn dùng chung.
- Phần kiểm tra riêng theo loại hồ sơ nằm ở submit_essay / _ensure_can_review.
  M4 chỉ cần thêm submit_project và điền nhánh PROJECT của _ensure_can_review.

Vòng đời: PENDING --duyệt--> APPROVED
          PENDING --từ chối--> REJECTED --sửa, gửi lại--> PENDING
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models.account import Account, CourseSection, Lecturer, Student
from app.models.enums import RegistrationType, Role, Status
from app.models.registration import (
    ProjectPeriod, SupervisorAssignment, TopicRegistration,
)
from app.repositories.registration import RegistrationRepository
from app.schemas.registration import RegistrationListItem, SubmitterOut
from app.services.base import BaseService

class RegistrationService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.repo = RegistrationRepository(db)

    # ================= gửi hồ sơ Tiểu luận =================
    async def submit_essay(
        self,
        account: Account,
        section_id: int,
        topic_title: str,
        description: str,
    ) -> TopicRegistration:
        """Tự rẽ nhánh: SV chưa có nhóm -> cá nhân; có nhóm -> nhóm trưởng gửi hộ."""
        student = await self._get_student(account)
        section = await self._get_section(section_id)
        self._ensure_window_open(section)

        if not await self.repo.is_student_in_section(section.id, student.id):
            raise ExceptionService.ForbiddenError(
                "Bạn không thuộc lớp học phần này!",
                error_code=ErrorCode.NOT_IN_SECTION,
            )

        group_id = await self.repo.find_student_group_in_section(section.id, student.id)
        if group_id is None:
            await self._check_personal(student, section)
        else:
            await self._check_group(student, section, group_id)

        reg = TopicRegistration(
            registration_type=RegistrationType.ESSAY,
            topic_title=topic_title.strip(),
            description=description.strip(),
            submitter_id=student.id,
            section_id=section.id,
            group_id=group_id,
            status=Status.PENDING,
            submit_count=1,
            submitted_at=self._now(),
        )
        self.repo.add(reg)
        await self._commit(reg, conflict_code=ErrorCode.ALREADY_REGISTERED)
        return reg

    async def _check_personal(self, student: Student, section: CourseSection) -> None:
        if section.min_members > 1:
            raise ExceptionService.BadRequestError(
                "Lớp này yêu cầu làm theo nhóm!",
                error_code=ErrorCode.PERSONAL_NOT_ALLOWED,
            )

        if await self.repo.has_personal_registration(section.id, student.id):
            raise ExceptionService.ConflictError(
                "Bạn đã có hồ sơ trong lớp này, hãy sửa và gửi lại hồ sơ cũ!",
                error_code=ErrorCode.ALREADY_REGISTERED,
            )
        
    async def _check_group(
        self, student: Student, section: CourseSection, group_id: int
    ) -> None:
        group = await self.repo.get_group(group_id)
        if group is None or group.section_id != section.id:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy nhóm trong lớp này!",
                error_code=ErrorCode.GROUP_NOT_FOUND,
            )

        member = await self.repo.get_group_member(group_id, student.id)
        if member is None or not member.is_leader:
            raise ExceptionService.ForbiddenError(
                "Chỉ nhóm trưởng mới được gửi hồ sơ!",
                error_code=ErrorCode.NOT_GROUP_LEADER,
            )

        count = await self.repo.count_group_members(group_id)
        if not section.min_members <= count <= section.max_members:
            raise ExceptionService.BadRequestError(
                f"Nhóm phải có từ {section.min_members} đến {section.max_members} thành viên!",
                error_code=ErrorCode.GROUP_SIZE_INVALID,
            )

        if await self.repo.has_group_registration(group_id):
            raise ExceptionService.ConflictError(
                "Nhóm đã có hồ sơ, hãy sửa và gửi lại hồ sơ cũ!",
                error_code=ErrorCode.ALREADY_REGISTERED,
            )

    # ================= sửa và gửi lại (dùng chung) =================
    async def resubmit(
        self,
        account: Account,
        registration_id: int,
        topic_title: str,
        description: str,
        proposed_lecturer_id: int | None = None,
    ) -> TopicRegistration:
        student = await self._get_student(account)
        reg = await self._get_registration(registration_id, lock=True)

        if reg.submitter_id != student.id:
            raise ExceptionService.ForbiddenError(
                "Bạn không phải người gửi hồ sơ này!",
                error_code=ErrorCode.NOT_OWNER,
            )
        if reg.status != Status.REJECTED:
            raise ExceptionService.ConflictError(
                "Chỉ hồ sơ bị từ chối mới được sửa và gửi lại!",
                error_code=ErrorCode.INVALID_STATUS,
            )
        self._ensure_window_open(await self._load_scope(reg))

        if reg.registration_type == RegistrationType.PROJECT and proposed_lecturer_id is not None:
            lecturer = await self.db.get(Lecturer, proposed_lecturer_id)
            if lecturer is None:
                raise ExceptionService.NotFoundError(
                    "Không tìm thấy giảng viên được đề xuất!",
                    error_code=ErrorCode.LECTURER_NOT_FOUND,
                )
            reg.proposed_lecturer_id = lecturer.id

        reg.topic_title = topic_title.strip()
        reg.description = description.strip()
        reg.status = Status.PENDING
        reg.submit_count += 1
        reg.submitted_at = self._now()
        # Xóa kết quả duyệt cũ để lượt duyệt mới bắt đầu sạch
        reg.rejection_reason = None
        reg.reviewer_id = None
        reg.reviewed_at = None

        await self._commit(reg, conflict_code=ErrorCode.ALREADY_REGISTERED)
        return reg

    # ================= duyệt / từ chối (dùng chung) =================
    async def approve(self, account: Account, registration_id: int) -> TopicRegistration:
        return await self._decide(account, registration_id, approve=True, reason=None)

    async def reject(
        self, account: Account, registration_id: int, reason: str | None
    ) -> TopicRegistration:
        return await self._decide(account, registration_id, approve=False, reason=reason)

    async def _decide(
        self, account: Account, registration_id: int, approve: bool, reason: str | None
    ) -> TopicRegistration:
        lecturer = await self._get_lecturer(account)
        reg = await self._get_registration(registration_id, lock=True)
        await self._ensure_can_review(reg, lecturer)

        if reg.status != Status.PENDING:
            raise ExceptionService.ConflictError(
                "Chỉ hồ sơ đang chờ duyệt mới được xử lý!",
                error_code=ErrorCode.INVALID_STATUS,
            )

        if approve:
            if reg.registration_type == RegistrationType.PROJECT:
                existing_asg = await self.db.scalar(
                    select(SupervisorAssignment).where(
                        SupervisorAssignment.period_id == reg.period_id,
                        SupervisorAssignment.student_id == reg.submitter_id,
                    )
                )
                if existing_asg is not None:
                    raise ExceptionService.ConflictError(
                        "Sinh viên này đã có giảng viên hướng dẫn trong đợt đồ án này!",
                        error_code=ErrorCode.SUPERVISOR_ALREADY_ASSIGNED,
                    )
                assignment = SupervisorAssignment(
                    period_id=reg.period_id,
                    student_id=reg.submitter_id,
                    lecturer_id=lecturer.id,
                )
                self.db.add(assignment)
                await self.db.flush()
                reg.assignment_id = assignment.id

            reg.status = Status.APPROVED
            reg.rejection_reason = None
        else:
            if not reason or not reason.strip():
                raise ExceptionService.BadRequestError(
                    "Cần nhập lý do khi từ chối!",
                    error_code=ErrorCode.REASON_REQUIRED,
                )
            reg.status = Status.REJECTED
            reg.rejection_reason = reason.strip()

        reg.reviewer_id = lecturer.id
        reg.reviewed_at = self._now()
        await self._commit(reg, conflict_code=ErrorCode.ALREADY_REGISTERED)
        return reg

    async def _ensure_can_review(self, reg: TopicRegistration, lecturer: Lecturer) -> None:
        if reg.registration_type == RegistrationType.ESSAY:
            section = await self._get_section(reg.section_id)
            if section.lecturer_id != lecturer.id:
                raise ExceptionService.ForbiddenError(
                    "Bạn không phụ trách lớp học phần này!",
                    error_code=ErrorCode.NOT_SECTION_LECTURER,
                )
            return
        # PROJECT: chỉ giảng viên được sinh viên chọn đề xuất mới được duyệt/từ chối
        if reg.proposed_lecturer_id != lecturer.id:
            raise ExceptionService.ForbiddenError(
                "Hồ sơ Đồ án này không được gửi cho bạn!",
                error_code=ErrorCode.NOT_PROPOSED_LECTURER,
            )

    # ================= nội bộ =================
    # ================= danh sách hồ sơ (dùng chung M3/M4) =================
    async def list_registrations(
        self,
        account: Account,
        section_id: int | None = None,
        status: Status | None = None,
    ) -> list[RegistrationListItem]:
        if account.role == Role.STUDENT:
            student = await self._get_student(account)
            if section_id is not None:
                section = await self._get_section(section_id)
                if not await self.repo.is_student_in_section(section.id, student.id):
                    raise ExceptionService.ForbiddenError(
                        "Bạn không thuộc lớp học phần này!",
                        error_code=ErrorCode.NOT_IN_SECTION,
                    )
            rows = await self.repo.list_for_student(student.id, section_id, status)
            return [self._build_list_item(r, s, g, student.id) for r, s, g in rows]

        if account.role == Role.LECTURER:
            lecturer = await self._get_lecturer(account)
            if section_id is not None:
                section = await self._get_section(section_id)
                if section.lecturer_id != lecturer.id:
                    raise ExceptionService.ForbiddenError(
                        "Bạn không phụ trách lớp học phần này!",
                        error_code=ErrorCode.NOT_SECTION_LECTURER,
                    )
            rows = await self.repo.list_for_lecturer(lecturer.id, section_id, status)
            return [self._build_list_item(r, s, g, None) for r, s, g in rows]

        raise ExceptionService.ForbiddenError(
            "Vai trò không hỗ trợ xem danh sách hồ sơ!",
            error_code=ErrorCode.FORBIDDEN,
        )

    def _build_list_item(
        self, reg: TopicRegistration, student: Student, group, current_student_id: int | None
    ) -> RegistrationListItem:
        return RegistrationListItem(
            id=reg.id,
            section_id=reg.section_id,
            group_id=reg.group_id,
            group_name=group.group_name if group else None,
            topic_title=reg.topic_title,
            description=reg.description,
            status=reg.status,
            submitter=SubmitterOut(
                student_id=student.id,
                student_code=student.student_code,
                full_name=student.full_name,
            ),
            submit_count=reg.submit_count,
            submitted_at=reg.submitted_at,
            rejection_reason=reg.rejection_reason,
            reviewed_at=reg.reviewed_at,
            can_resubmit=(
                current_student_id is not None
                and reg.status == Status.REJECTED
                and reg.submitter_id == current_student_id
            ),
        )
    
    def _ensure_window_open(self, scope: CourseSection | ProjectPeriod) -> None:
        """Lớp học phần và đợt Đồ án cùng có registration_start_at / registration_deadline."""
        now = self._now()
        start, end = scope.registration_start_at, scope.registration_deadline
        if (start and now < start) or (end and now > end):
            raise ExceptionService.BadRequestError(
                "Hiện không trong thời gian đăng ký!",
                error_code=ErrorCode.REGISTRATION_CLOSED,
            )

    async def _load_scope(self, reg: TopicRegistration) -> CourseSection | ProjectPeriod:
        if reg.registration_type == RegistrationType.ESSAY:
            return await self._get_section(reg.section_id)
        scope = await self.repo.get_period(reg.period_id)
        if scope is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy đợt đồ án!",
                error_code=ErrorCode.PERIOD_NOT_FOUND,
            )
        return scope

    async def _get_student(self, account: Account) -> Student:
        student = await self.repo.get_student(account.id)
        if student is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải sinh viên!",
                error_code=ErrorCode.NOT_STUDENT,
            )
        return student

    async def _get_lecturer(self, account: Account) -> Lecturer:
        lecturer = await self.repo.get_lecturer(account.id)
        if lecturer is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải giảng viên!",
                error_code=ErrorCode.NOT_LECTURER,
            )
        return lecturer

    async def _get_section(self, section_id: int | None) -> CourseSection:
        section = await self.repo.get_section(section_id)
        if section is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy lớp học phần!",
                error_code=ErrorCode.SECTION_NOT_FOUND,
            )
        return section

    async def _get_registration(
        self, registration_id: int, lock: bool = False
    ) -> TopicRegistration:
        reg = await self.repo.get_registration(registration_id, lock=lock)
        if reg is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy hồ sơ đăng ký!",
                error_code=ErrorCode.REGISTRATION_NOT_FOUND,
            )
        return reg

