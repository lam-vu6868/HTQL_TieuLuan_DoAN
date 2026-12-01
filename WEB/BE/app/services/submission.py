from datetime import datetime
from pathlib import Path

from fastapi import UploadFile

from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models import Account
from app.models.enums import RegistrationType, Role, Status
from app.models.registration import TopicRegistration
from app.models.submission import Submission
from app.repositories.registration import RegistrationRepository
from app.repositories.submission import SubmissionRepository
from app.schemas.submission import SubmissionOut, SubmissionSlot
from app.services.base import BaseService
from app.services.file_storage import FileStorage


class SubmissionService(BaseService):
    def __init__(self, db) -> None:
        super().__init__(db)
        self.repo = SubmissionRepository(db)
        self.regs = RegistrationRepository(db)   # dùng lại hàm tra cứu hồ sơ/lớp/nhóm
        self.storage = FileStorage()

    # ==================== nộp / thay file ====================
    async def submit(
        self, account: Account, registration_id: int,
        milestone_id: int | None, file: UploadFile,
    ) -> Submission:
        student = await self.regs.get_student(account.id)
        if not student:
            raise ExceptionService.ForbiddenError("Chỉ sinh viên mới được nộp bài",
                                 error_code=ErrorCode.NOT_STUDENT)

        # khóa hàng hồ sơ: hai request nộp cùng lúc sẽ xếp hàng, không đua upsert
        reg = await self.regs.get_registration(registration_id, lock=True)
        if not reg:
            raise ExceptionService.NotFoundError("Không tìm thấy hồ sơ",
                                error_code=ErrorCode.REGISTRATION_NOT_FOUND)
        if reg.status != Status.APPROVED:
            raise ExceptionService.ConflictError("Chỉ hồ sơ đã được duyệt mới được nộp bài",
                                error_code=ErrorCode.INVALID_STATUS)

        await self._assert_can_submit(reg, student.id)
        deadline = await self._resolve_deadline(reg, milestone_id)

        if await self.repo.has_result(reg.id):
            raise ExceptionService.ConflictError("Hồ sơ đã có điểm, không thể nộp hoặc thay file",
                                error_code=ErrorCode.RESULT_LOCKED)

        original_name = Path(file.filename or "").name or "file"
        new_path = await self.storage.save(reg.id, file)   # lưu file mới TRƯỚC
        now = self._now()
        old_path: str | None = None
        try:
            sub = await self.repo.get_submission(reg.id, milestone_id)
            if sub:   # thay file: ghi đè bài hiện hành
                old_path = sub.file_path
                sub.file_path = new_path
                sub.original_filename = original_name
                sub.submitted_by_id = student.id
                sub.submitted_at = now
                sub.is_late = now > deadline
            else:
                sub = Submission(
                    registration_id=reg.id, milestone_id=milestone_id,
                    submitted_by_id=student.id, file_path=new_path,
                    original_filename=original_name,
                    submitted_at=now, is_late=now > deadline,
                )
                self.repo.add(sub)
            await self._commit(sub)                        # rồi commit DB
        except Exception:
            await self.storage.delete(new_path)            # lỗi → dọn file mới, bài cũ còn nguyên
            raise

        if old_path:
            await self.storage.delete(old_path)            # cuối cùng mới xóa file cũ
        return sub

    # ==================== danh sách ô nộp ====================
    async def list_slots(self, account: Account, registration_id: int) -> list[SubmissionSlot]:
        reg = await self._get_viewable(account, registration_id)
        subs = await self.repo.list_submissions(reg.id)
        by_milestone = {s.milestone_id: s for s in subs}
        now = self._now()

        def make(mid, name, seq, final, deadline) -> SubmissionSlot:
            sub = by_milestone.get(mid)
            return SubmissionSlot(
                milestone_id=mid, milestone_name=name, sequence_no=seq,
                is_final=final, deadline=deadline,
                is_overdue=bool(sub is None and deadline and now > deadline),
                submission=SubmissionOut.model_validate(sub) if sub else None,
            )

        if reg.registration_type == RegistrationType.ESSAY:
            section = await self.regs.get_section(reg.section_id)
            deadline = section.submission_deadline if section else None
            return [make(None, "Bài nộp tiểu luận", 1, True, deadline)]

        if reg.assignment_id is None:
            return []
        milestones = await self.repo.list_milestones(reg.assignment_id)
        return [make(m.id, m.milestone_name, m.sequence_no, m.is_final, m.deadline)
                for m in milestones]

    # ==================== tải file ====================
    async def get_download(self, account: Account, submission_id: int) -> tuple[Path, str]:
        sub = await self.repo.get_submission_by_id(submission_id)
        if not sub:
            raise ExceptionService.NotFoundError("Không tìm thấy bài nộp",
                                error_code=ErrorCode.SUBMISSION_NOT_FOUND)
        await self._get_viewable(account, sub.registration_id)
        return self.storage.open_path(sub.file_path), sub.original_filename

    # ==================== helper nghiệp vụ ====================
    async def _assert_can_submit(self, reg: TopicRegistration, student_id: int) -> None:
        if reg.group_id is not None:   # nhóm: chỉ nhóm trưởng nộp
            member = await self.regs.get_group_member(reg.group_id, student_id)
            if not member or not member.is_leader:
                raise ExceptionService.ForbiddenError("Chỉ nhóm trưởng mới được nộp bài",
                                     error_code=ErrorCode.NOT_GROUP_LEADER)
        elif reg.submitter_id != student_id:
            raise ExceptionService.ForbiddenError("Bạn không phải chủ hồ sơ này",
                                 error_code=ErrorCode.NOT_OWNER)

    async def _resolve_deadline(
        self, reg: TopicRegistration, milestone_id: int | None
    ) -> datetime:
        """Hạn chung: có mốc → hạn mốc; không có (Tiểu luận) → hạn của lớp."""
        if reg.registration_type == RegistrationType.ESSAY:
            if milestone_id is not None:
                raise ExceptionService.BadRequestError("Tiểu luận không có mốc nộp",
                                      error_code=ErrorCode.MILESTONE_NOT_ALLOWED)
            section = await self.regs.get_section(reg.section_id)
            deadline = section.submission_deadline if section else None
            if deadline is None:
                raise ExceptionService.BadRequestError("Môn học chưa set hạn nộp",
                                      error_code=ErrorCode.DEADLINE_NOT_SET)
            return deadline

        if milestone_id is None:
            raise ExceptionService.BadRequestError("Đồ án phải chọn mốc nộp",
                                  error_code=ErrorCode.MILESTONE_REQUIRED)
        milestone = await self.repo.get_milestone(milestone_id)
        if not milestone or milestone.assignment_id != reg.assignment_id:
            raise ExceptionService.NotFoundError("Mốc nộp không tồn tại hoặc không thuộc hồ sơ này",
                                error_code=ErrorCode.MILESTONE_NOT_FOUND)
        if milestone.deadline is None:
            raise ExceptionService.BadRequestError("Mốc này chưa set hạn nộp",
                                  error_code=ErrorCode.DEADLINE_NOT_SET)
        return milestone.deadline

    async def _get_viewable(self, account: Account, registration_id: int) -> TopicRegistration:
        reg = await self.regs.get_registration(registration_id)
        if not reg:
            raise ExceptionService.NotFoundError("Không tìm thấy hồ sơ",
                                error_code=ErrorCode.REGISTRATION_NOT_FOUND)

        if account.role == Role.MANAGER:
            return reg

        if account.role == Role.STUDENT:
            student = await self.regs.get_student(account.id)
            if not student:
                raise ExceptionService.ForbiddenError("Không phải sinh viên", error_code=ErrorCode.NOT_STUDENT)
            if reg.submitter_id == student.id:
                return reg
            if reg.group_id and await self.regs.get_group_member(reg.group_id, student.id):
                return reg
            raise ExceptionService.ForbiddenError("Bạn không thuộc hồ sơ này", error_code=ErrorCode.NOT_OWNER)

        lecturer = await self.regs.get_lecturer(account.id)
        if not lecturer:
            raise ExceptionService.ForbiddenError("Không phải giảng viên", error_code=ErrorCode.NOT_LECTURER)
        if reg.registration_type == RegistrationType.ESSAY:
            section = await self.regs.get_section(reg.section_id)
            owner_id = section.lecturer_id if section else None
        else:
            assignment = await self.repo.get_assignment(reg.assignment_id)
            owner_id = assignment.lecturer_id if assignment else None
        if owner_id != lecturer.id:
            raise ExceptionService.ForbiddenError("Hồ sơ này không thuộc lớp/đồ án bạn phụ trách",
                                 error_code=ErrorCode.NOT_SECTION_LECTURER)
        return reg

