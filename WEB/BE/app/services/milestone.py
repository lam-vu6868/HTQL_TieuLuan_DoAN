"""Nghiệp vụ M5: Đặt mốc nộp tiến độ & xem kế hoạch thời gian Đồ án tốt nghiệp.

Quy tắc chính:
- Chỉ GVHD của phân công (`supervisor_assignments.lecturer_id`) được tạo/sửa/xóa mốc.
- Thứ tự `sequence_no` phải duy nhất trong cùng một phân công.
- Mỗi phân công chỉ được có tối đa 1 mốc cuối (`is_final=True`).
- Không cho xóa mốc đã có sinh viên nộp bài.
"""

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models.account import Account, Lecturer, Student
from app.models.enums import Role
from app.models.registration import SupervisorAssignment
from app.models.submission import Milestone, Submission
from app.repositories.milestone import MilestoneRepository
from app.schemas.milestone import MilestoneCreateIn, MilestoneOut, MilestoneUpdateIn
from app.services.base import BaseService


class MilestoneService(BaseService):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db)
        self.repo = MilestoneRepository(db)

    # ================= xem danh sách mốc =================
    async def list_milestones(
        self, account: Account, assignment_id: int | None = None
    ) -> list[MilestoneOut]:
        """Lấy danh sách mốc nộp theo quyền (SV xem đồ án của mình, GV xem SV mình hướng dẫn)."""
        if account.role == Role.STUDENT:
            student = await self._get_student(account)
            if assignment_id is not None:
                assignment = await self._get_assignment(assignment_id)
                if assignment.student_id != student.id:
                    raise ExceptionService.ForbiddenError(
                        "Bạn không phải sinh viên của phân công đồ án này!",
                        error_code=ErrorCode.NOT_OWNER,
                    )
                assignment_ids = [assignment.id]
            else:
                assignment_ids = await self.repo.list_assignment_ids_for_student(student.id)

        elif account.role == Role.LECTURER:
            lecturer = await self._get_lecturer(account)
            if assignment_id is not None:
                assignment = await self._get_assignment(assignment_id)
                if assignment.lecturer_id != lecturer.id:
                    raise ExceptionService.ForbiddenError(
                        "Bạn không phải giảng viên hướng dẫn của phân công này!",
                        error_code=ErrorCode.NOT_SUPERVISOR,
                    )
                assignment_ids = [assignment.id]
            else:
                assignment_ids = await self.repo.list_assignment_ids_for_lecturer(lecturer.id)

        elif account.role == Role.MANAGER:
            if assignment_id is None:
                raise ExceptionService.BadRequestError(
                    "Quản lý cần truyền `assignment_id` khi xem mốc!",
                    error_code=ErrorCode.INVALID_CONFIG,
                )
            assignment = await self._get_assignment(assignment_id)
            assignment_ids = [assignment.id]
        else:
            raise ExceptionService.ForbiddenError(
                "Vai trò không được phép xem mốc nộp!",
                error_code=ErrorCode.FORBIDDEN,
            )

        rows = await self.repo.list_by_assignment_ids(assignment_ids)
        now = self._now()
        return [self._to_out(ms, sub, now) for ms, sub in rows]

    # ================= tạo mốc mới =================
    async def create_milestone(
        self, account: Account, body: MilestoneCreateIn
    ) -> MilestoneOut:
        """GVHD tạo mốc nộp mới cho sinh viên mình hướng dẫn."""
        lecturer = await self._get_lecturer(account)
        assignment = await self._get_assignment(body.assignment_id, lock=True)
        self._ensure_supervisor(assignment, lecturer)

        if await self.repo.has_sequence(assignment.id, body.sequence_no):
            raise ExceptionService.ConflictError(
                f"Phân công này đã có mốc thứ tự số {body.sequence_no}!",
                error_code=ErrorCode.MILESTONE_SEQUENCE_DUPLICATE,
            )
        if body.is_final and await self.repo.get_final_milestone(assignment.id) is not None:
            raise ExceptionService.ConflictError(
                "Phân công này đã có mốc cuối (is_final=True), không thể tạo thêm mốc cuối thứ hai!",
                error_code=ErrorCode.FINAL_MILESTONE_DUPLICATE,
            )

        ms = Milestone(
            assignment_id=assignment.id,
            milestone_name=body.milestone_name,
            sequence_no=body.sequence_no,
            deadline=self._ensure_tz(body.deadline),
            is_final=body.is_final,
        )
        self.repo.add(ms)
        await self._commit(ms)
        return self._to_out(ms, None, self._now())

    # ================= cập nhật mốc =================
    async def update_milestone(
        self, account: Account, milestone_id: int, body: MilestoneUpdateIn
    ) -> MilestoneOut:
        """GVHD cập nhật tên mốc, thứ tự, hạn nộp hoặc cờ mốc cuối."""
        lecturer = await self._get_lecturer(account)
        ms = await self._get_milestone(milestone_id, lock=True)
        assignment = await self._get_assignment(ms.assignment_id, lock=True)
        self._ensure_supervisor(assignment, lecturer)

        if body.sequence_no is not None and body.sequence_no != ms.sequence_no:
            if await self.repo.has_sequence(assignment.id, body.sequence_no, exclude_id=ms.id):
                raise ExceptionService.ConflictError(
                    f"Phân công này đã có mốc thứ tự số {body.sequence_no}!",
                    error_code=ErrorCode.MILESTONE_SEQUENCE_DUPLICATE,
                )
            ms.sequence_no = body.sequence_no

        if body.is_final is True and not ms.is_final:
            if await self.repo.get_final_milestone(assignment.id, exclude_id=ms.id) is not None:
                raise ExceptionService.ConflictError(
                    "Phân công này đã có mốc cuối khác, hãy bỏ cờ mốc cuối cũ trước!",
                    error_code=ErrorCode.FINAL_MILESTONE_DUPLICATE,
                )
        if body.is_final is not None:
            ms.is_final = body.is_final

        if body.milestone_name is not None:
            ms.milestone_name = body.milestone_name
        if body.deadline is not None:
            ms.deadline = self._ensure_tz(body.deadline)

        await self._commit(ms)
        rows = await self.repo.list_by_assignment_ids([assignment.id])
        now = self._now()
        for item_ms, item_sub in rows:
            if item_ms.id == ms.id:
                return self._to_out(item_ms, item_sub, now)
        return self._to_out(ms, None, now)

    # ================= xóa mốc =================
    async def delete_milestone(self, account: Account, milestone_id: int) -> None:
        """GVHD xóa mốc nộp (chặn nếu mốc đã có sinh viên nộp bài)."""
        lecturer = await self._get_lecturer(account)
        ms = await self._get_milestone(milestone_id, lock=True)
        assignment = await self._get_assignment(ms.assignment_id)
        self._ensure_supervisor(assignment, lecturer)

        if await self.repo.has_submissions(ms.id):
            raise ExceptionService.ConflictError(
                "Mốc này đã có bài nộp của sinh viên, không thể xóa!",
                error_code=ErrorCode.MILESTONE_HAS_SUBMISSIONS,
            )

        await self.repo.delete(ms)
        await self._commit()

    # ================= hàm nội bộ =================
    @staticmethod
    def _to_out(ms: Milestone, sub: Submission | None, now: datetime) -> MilestoneOut:
        """Chuyển cặp (Milestone, Submission | None) thành MilestoneOut kèm cờ quá hạn/đã nộp."""
        return MilestoneOut(
            id=ms.id,
            assignment_id=ms.assignment_id,
            milestone_name=ms.milestone_name,
            sequence_no=ms.sequence_no,
            deadline=ms.deadline,
            is_final=ms.is_final,
            is_overdue=(sub is None and now > ms.deadline),
            has_submission=(sub is not None),
            submission_id=sub.id if sub else None,
            submitted_at=sub.submitted_at if sub else None,
            is_late=sub.is_late if sub else None,
        )

    @staticmethod
    def _ensure_tz(dt: datetime) -> datetime:
        """Đảm bảo datetime luôn có múi giờ (mặc định UTC nếu client gửi dạng naive)."""
        return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)

    @staticmethod
    def _ensure_supervisor(assignment: SupervisorAssignment, lecturer: Lecturer) -> None:
        """Kiểm tra giảng viên đang đăng nhập có đúng là GVHD của phân công không."""
        if assignment.lecturer_id != lecturer.id:
            raise ExceptionService.ForbiddenError(
                "Bạn không phải giảng viên hướng dẫn của phân công này!",
                error_code=ErrorCode.NOT_SUPERVISOR,
            )

    async def _get_assignment(
        self, assignment_id: int, lock: bool = False
    ) -> SupervisorAssignment:
        """Lấy phân công GVHD theo ID, ném 404 ASSIGNMENT_NOT_FOUND nếu không tồn tại."""
        assignment = await self.repo.get_assignment(assignment_id, lock=lock)
        if assignment is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy phân công giảng viên hướng dẫn!",
                error_code=ErrorCode.ASSIGNMENT_NOT_FOUND,
            )
        return assignment

    async def _get_milestone(self, milestone_id: int, lock: bool = False) -> Milestone:
        """Lấy mốc nộp theo ID, ném 404 MILESTONE_NOT_FOUND nếu không tồn tại."""
        ms = await self.repo.get_milestone(milestone_id, lock=lock)
        if ms is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy mốc nộp!",
                error_code=ErrorCode.MILESTONE_NOT_FOUND,
            )
        return ms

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
