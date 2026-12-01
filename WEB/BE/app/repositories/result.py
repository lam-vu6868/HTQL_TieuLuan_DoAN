"""Repository cho M6 (Nhận xét bài nộp, chấm điểm, công bố điểm & thống kê).

Chỉ truy cập dữ liệu bằng SQLAlchemy 2.0 Async, không chứa quy tắc nghiệp vụ
và không ném AppException — mọi kiểm tra quyền/trạng thái nằm ở ResultService.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import and_, case, func, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Course, CourseSection, Lecturer, Student
from app.models.enums import PublishStatus, RegistrationType, Status
from app.models.registration import (
    EssayGroup, GroupMember, ProjectPeriod, SupervisorAssignment, TopicRegistration,
)
from app.models.submission import Milestone, Result, Submission


def _approved_participants():
    """Subquery (registration_id, student_id): mỗi SV thuộc hồ sơ APPROVED là 1 dòng.

    - Nhánh 1: hồ sơ cá nhân (group_id IS NULL) -> lấy submitter_id.
    - Nhánh 2: hồ sơ nhóm (group_id IS NOT NULL) -> lấy toàn bộ thành viên trong group_members.
    """
    return union_all(
        select(
            TopicRegistration.id.label("registration_id"),
            TopicRegistration.submitter_id.label("student_id"),
        ).where(
            TopicRegistration.status == Status.APPROVED,
            TopicRegistration.group_id.is_(None),
        ),
        select(
            TopicRegistration.id.label("registration_id"),
            GroupMember.student_id.label("student_id"),
        )
        .join(GroupMember, GroupMember.group_id == TopicRegistration.group_id)
        .where(TopicRegistration.status == Status.APPROVED),
    ).subquery()


class ResultRepository:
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

    # ================= hồ sơ, phạm vi & thành viên cần chấm =================
    async def get_registration(
        self, registration_id: int, lock: bool = False
    ) -> TopicRegistration | None:
        """Lấy 1 hồ sơ đăng ký theo ID; lock=True để khóa dòng (FOR UPDATE) tránh ghi đè đồng thời."""
        stmt = select(TopicRegistration).where(TopicRegistration.id == registration_id)
        if lock:
            stmt = stmt.with_for_update()
        return await self.db.scalar(stmt)

    async def get_section(self, section_id: int | None) -> CourseSection | None:
        """Lấy thông tin lớp học phần theo section_id (dùng cho Tiểu luận)."""
        return await self.db.get(CourseSection, section_id) if section_id else None

    async def get_period(self, period_id: int | None) -> ProjectPeriod | None:
        """Lấy thông tin đợt Đồ án theo period_id."""
        return await self.db.get(ProjectPeriod, period_id) if period_id else None

    async def get_assignment(self, assignment_id: int | None) -> SupervisorAssignment | None:
        """Lấy thông tin phân công GVHD theo assignment_id (dùng cho Đồ án)."""
        return await self.db.get(SupervisorAssignment, assignment_id) if assignment_id else None

    async def list_registration_students(self, reg: TopicRegistration) -> list[Student]:
        """Trả danh sách sinh viên cần chấm của 1 hồ sơ (cá nhân -> 1 SV; nhóm -> cả nhóm)."""
        if reg.group_id is not None:
            stmt = (
                select(Student)
                .join(GroupMember, GroupMember.student_id == Student.id)
                .where(GroupMember.group_id == reg.group_id)
                .order_by(GroupMember.is_leader.desc(), Student.student_code)
            )
            return list((await self.db.scalars(stmt)).all())

        student = await self.db.get(Student, reg.submitter_id)
        return [student] if student else []

    # ================= bài nộp & nhận xét =================
    async def get_submission(
        self, submission_id: int, lock: bool = False
    ) -> Submission | None:
        """Lấy 1 bài nộp theo ID; lock=True để khóa dòng khi GV lưu nhận xét."""
        stmt = select(Submission).where(Submission.id == submission_id)
        if lock:
            stmt = stmt.with_for_update()
        return await self.db.scalar(stmt)

    async def list_submissions_by_registration(
        self, registration_id: int
    ) -> list[tuple[Submission, Student, Milestone | None, Lecturer | None]]:
        """Lấy toàn bộ bài nộp của 1 hồ sơ kèm người nộp, mốc (nếu Đồ án) và GV nhận xét."""
        stmt = (
            select(Submission, Student, Milestone, Lecturer)
            .join(Student, Student.id == Submission.submitted_by_id)
            .outerjoin(Milestone, Milestone.id == Submission.milestone_id)
            .outerjoin(Lecturer, Lecturer.id == Submission.feedback_by_id)
            .where(Submission.registration_id == registration_id)
            .order_by(Milestone.sequence_no.asc().nulls_first(), Submission.id.asc())
        )
        return list((await self.db.execute(stmt)).all())

    # ================= điểm số =================
    async def get_result(self, registration_id: int, student_id: int) -> Result | None:
        """Lấy dòng điểm của đúng 1 sinh viên trong 1 hồ sơ (theo PK ghép)."""
        return await self.db.get(Result, (registration_id, student_id))

    async def list_results_by_registration(self, registration_id: int) -> list[Result]:
        """Lấy toàn bộ các dòng điểm hiện có của 1 hồ sơ."""
        stmt = (
            select(Result)
            .where(Result.registration_id == registration_id)
            .order_by(Result.student_id)
        )
        return list((await self.db.scalars(stmt)).all())

    async def upsert_result(
        self,
        *,
        registration_id: int,
        student_id: int,
        score: Decimal,
        entered_by_id: int,
        entered_at: datetime,
    ) -> Result:
        """Thêm mới hoặc cập nhật điểm cho 1 sinh viên trong hồ sơ."""
        current = await self.get_result(registration_id, student_id)
        if current is None:
            current = Result(
                registration_id=registration_id,
                student_id=student_id,
                score=score,
                entered_by_id=entered_by_id,
                entered_at=entered_at,
                publish_status=PublishStatus.UNPUBLISHED,
            )
            self.db.add(current)
        else:
            current.score = score
            current.entered_by_id = entered_by_id
            current.entered_at = entered_at
        return current

    async def list_student_published_results(
        self, student_id: int
    ) -> list[tuple[Result, TopicRegistration, CourseSection | None, ProjectPeriod | None]]:
        """Chỉ trả các dòng điểm đã PUBLISHED của đúng sinh viên được hỏi."""
        stmt = (
            select(Result, TopicRegistration, CourseSection, ProjectPeriod)
            .join(TopicRegistration, TopicRegistration.id == Result.registration_id)
            .outerjoin(CourseSection, CourseSection.id == TopicRegistration.section_id)
            .outerjoin(ProjectPeriod, ProjectPeriod.id == TopicRegistration.period_id)
            .where(
                Result.student_id == student_id,
                Result.publish_status == PublishStatus.PUBLISHED,
                TopicRegistration.status == Status.APPROVED,
            )
            .order_by(Result.published_at.desc(), Result.registration_id.desc())
        )
        return list((await self.db.execute(stmt)).all())

    # ================= công bố & thống kê =================
    async def list_pending_publication(
        self,
    ) -> list[tuple[TopicRegistration, CourseSection | None, ProjectPeriod | None, EssayGroup | None]]:
        """Lấy các hồ sơ APPROVED đã đủ điểm cho mọi thành viên nhưng chưa công bố hết."""
        participants = _approved_participants()
        pending_ids = (
            select(TopicRegistration.id)
            .join(participants, participants.c.registration_id == TopicRegistration.id)
            .outerjoin(
                Result,
                and_(
                    Result.registration_id == participants.c.registration_id,
                    Result.student_id == participants.c.student_id,
                ),
            )
            .group_by(TopicRegistration.id)
            .having(func.count(Result.student_id) == func.count(participants.c.student_id))
            .having(
                func.count(Result.student_id).filter(
                    Result.publish_status != PublishStatus.PUBLISHED
                )
                > 0
            )
            .subquery()
        )
        stmt = (
            select(TopicRegistration, CourseSection, ProjectPeriod, EssayGroup)
            .join(pending_ids, pending_ids.c.id == TopicRegistration.id)
            .outerjoin(CourseSection, CourseSection.id == TopicRegistration.section_id)
            .outerjoin(ProjectPeriod, ProjectPeriod.id == TopicRegistration.period_id)
            .outerjoin(EssayGroup, EssayGroup.id == TopicRegistration.group_id)
            .order_by(TopicRegistration.id)
        )
        return list((await self.db.execute(stmt)).all())

    async def list_sections_for_scopes(
        self, lecturer_id: int | None = None
    ) -> list[tuple[CourseSection, Course]]:
        """Lấy danh sách lớp học phần (tất cả cho MANAGER, hoặc của riêng GV)."""
        stmt = (
            select(CourseSection, Course)
            .join(Course, Course.id == CourseSection.course_id)
            .order_by(CourseSection.academic_year.desc(), CourseSection.semester.desc(), CourseSection.section_code)
        )
        if lecturer_id is not None:
            stmt = stmt.where(CourseSection.lecturer_id == lecturer_id)
        return list((await self.db.execute(stmt)).all())

    async def list_all_periods(self) -> list[ProjectPeriod]:
        """Lấy toàn bộ đợt Đồ án để hiển thị dropdown thống kê."""
        stmt = select(ProjectPeriod).order_by(
            ProjectPeriod.academic_year.desc(),
            ProjectPeriod.semester.desc(),
            ProjectPeriod.period_code,
        )
        return list((await self.db.scalars(stmt)).all())

    async def get_statistics(
        self,
        *,
        registration_type: RegistrationType,
        scope_id: int,
        lecturer_id: int | None = None,
    ) -> tuple[int, int, int]:
        """Đếm số sinh viên (passed, failed, ungraded) trong 1 lớp Tiểu luận hoặc 1 đợt Đồ án.

        - Tiểu luận dùng ngưỡng `course_sections.pass_threshold`.
        - Đồ án dùng `topic_registrations.pass_threshold`, mặc định 4.00 nếu NULL.
        - Nếu truyền `lecturer_id` với Đồ án -> chỉ thống kê SV thuộc phân công của GV đó.
        """
        participants = _approved_participants()
        threshold = case(
            (TopicRegistration.registration_type == RegistrationType.ESSAY, CourseSection.pass_threshold),
            else_=func.coalesce(TopicRegistration.pass_threshold, Decimal("4.00")),
        )
        stmt = (
            select(
                func.count().filter(Result.score >= threshold),
                func.count().filter(Result.score < threshold),
                func.count().filter(Result.score.is_(None)),
            )
            .select_from(participants)
            .join(TopicRegistration, TopicRegistration.id == participants.c.registration_id)
            .outerjoin(CourseSection, CourseSection.id == TopicRegistration.section_id)
            .outerjoin(
                Result,
                and_(
                    Result.registration_id == participants.c.registration_id,
                    Result.student_id == participants.c.student_id,
                ),
            )
            .where(TopicRegistration.registration_type == registration_type)
        )

        if registration_type == RegistrationType.ESSAY:
            stmt = stmt.where(TopicRegistration.section_id == scope_id)
        else:
            stmt = stmt.where(TopicRegistration.period_id == scope_id)
            if lecturer_id is not None:
                stmt = stmt.join(
                    SupervisorAssignment,
                    SupervisorAssignment.id == TopicRegistration.assignment_id,
                ).where(SupervisorAssignment.lecturer_id == lecturer_id)

        passed, failed, ungraded = (await self.db.execute(stmt)).one()
        return int(passed), int(failed), int(ungraded)
