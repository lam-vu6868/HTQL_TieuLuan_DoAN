"""Repository cho M5 (Quản lý mốc nộp tiến độ Đồ án tốt nghiệp).

Chỉ truy cập dữ liệu bằng SQLAlchemy 2.0 Async, không chứa quy tắc nghiệp vụ
và không ném AppException — mọi kiểm tra quyền/ràng buộc nằm ở MilestoneService.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Lecturer, Student
from app.models.registration import ProjectPeriod, SupervisorAssignment
from app.models.submission import Milestone, Submission


class MilestoneRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ================= tài khoản =================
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

    # ================= phân công GVHD =================
    async def get_assignment(
        self, assignment_id: int, lock: bool = False
    ) -> SupervisorAssignment | None:
        """Lấy thông tin phân công GVHD theo ID; lock=True để tránh đua khi tạo/sửa mốc."""
        stmt = select(SupervisorAssignment).where(SupervisorAssignment.id == assignment_id)
        if lock:
            stmt = stmt.with_for_update()
        return await self.db.scalar(stmt)

    async def list_assignment_ids_for_student(self, student_id: int) -> list[int]:
        """Lấy danh sách assignment_id thuộc về một sinh viên."""
        stmt = (
            select(SupervisorAssignment.id)
            .where(SupervisorAssignment.student_id == student_id)
            .order_by(SupervisorAssignment.id)
        )
        return list((await self.db.scalars(stmt)).all())

    async def list_assignment_ids_for_lecturer(self, lecturer_id: int) -> list[int]:
        """Lấy danh sách assignment_id do một giảng viên hướng dẫn."""
        stmt = (
            select(SupervisorAssignment.id)
            .where(SupervisorAssignment.lecturer_id == lecturer_id)
            .order_by(SupervisorAssignment.id)
        )
        return list((await self.db.scalars(stmt)).all())

    async def get_assignment_info(
        self, assignment_id: int
    ) -> tuple[SupervisorAssignment, Student, Lecturer, ProjectPeriod] | None:
        """Lấy thông tin chi tiết phân công kèm sinh viên, giảng viên và đợt Đồ án."""
        stmt = (
            select(SupervisorAssignment, Student, Lecturer, ProjectPeriod)
            .join(Student, Student.id == SupervisorAssignment.student_id)
            .join(Lecturer, Lecturer.id == SupervisorAssignment.lecturer_id)
            .join(ProjectPeriod, ProjectPeriod.id == SupervisorAssignment.period_id)
            .where(SupervisorAssignment.id == assignment_id)
        )
        row = (await self.db.execute(stmt)).first()
        return tuple(row) if row else None

    # ================= mốc nộp =================
    async def get_milestone(
        self, milestone_id: int, lock: bool = False
    ) -> Milestone | None:
        """Lấy 1 mốc nộp theo ID; lock=True khi cập nhật hoặc xóa mốc."""
        stmt = select(Milestone).where(Milestone.id == milestone_id)
        if lock:
            stmt = stmt.with_for_update()
        return await self.db.scalar(stmt)

    async def list_by_assignment_ids(
        self, assignment_ids: list[int]
    ) -> list[tuple[Milestone, Submission | None]]:
        """Lấy toàn bộ mốc nộp thuộc danh sách phân công, kèm bài nộp hiện hành (nếu có)."""
        if not assignment_ids:
            return []
        stmt = (
            select(Milestone, Submission)
            .outerjoin(Submission, Submission.milestone_id == Milestone.id)
            .where(Milestone.assignment_id.in_(assignment_ids))
            .order_by(Milestone.assignment_id.asc(), Milestone.sequence_no.asc())
        )
        return list((await self.db.execute(stmt)).all())

    async def has_sequence(
        self, assignment_id: int, sequence_no: int, exclude_id: int | None = None
    ) -> bool:
        """Kiểm tra phân công đã có mốc mang thứ tự `sequence_no` hay chưa."""
        stmt = select(Milestone.id).where(
            Milestone.assignment_id == assignment_id,
            Milestone.sequence_no == sequence_no,
        )
        if exclude_id is not None:
            stmt = stmt.where(Milestone.id != exclude_id)
        return (await self.db.scalar(stmt.limit(1))) is not None

    async def get_final_milestone(
        self, assignment_id: int, exclude_id: int | None = None
    ) -> Milestone | None:
        """Tìm mốc cuối (`is_final=True`) hiện có của phân công (dùng để chặn tạo trùng 2 mốc cuối)."""
        stmt = select(Milestone).where(
            Milestone.assignment_id == assignment_id,
            Milestone.is_final.is_(True),
        )
        if exclude_id is not None:
            stmt = stmt.where(Milestone.id != exclude_id)
        return await self.db.scalar(stmt.limit(1))

    async def has_submissions(self, milestone_id: int) -> bool:
        """Kiểm tra mốc đã có bài nộp hay chưa (chặn xóa mốc đã có sinh viên nộp)."""
        found = await self.db.scalar(
            select(Submission.id).where(Submission.milestone_id == milestone_id).limit(1)
        )
        return found is not None

    # ================= ghi / xóa thuần =================
    def add(self, milestone: Milestone) -> None:
        """Đưa mốc mới vào session chờ flush/commit."""
        self.db.add(milestone)

    async def delete(self, milestone: Milestone) -> None:
        """Đánh dấu xóa mốc trong session chờ commit."""
        await self.db.delete(milestone)
