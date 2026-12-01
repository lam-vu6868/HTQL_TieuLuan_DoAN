"""Nghiệp vụ M6: Nhận xét bài nộp, chấm điểm, chỉnh ngưỡng đạt, công bố & thống kê.

Dùng chung cho cả Tiểu luận (ESSAY) và Đồ án (PROJECT):
- Tiểu luận: quyền GV lấy từ `course_sections.lecturer_id`, ngưỡng đạt lấy từ lớp,
  hỗ trợ 2 chế độ chấm SHARED (chung cả nhóm) và INDIVIDUAL (riêng từng SV).
- Đồ án: quyền GV lấy từ `supervisor_assignments.lecturer_id`, ngưỡng đạt lấy từ
  `topic_registrations.pass_threshold` (mặc định 4.00, GVHD được chỉnh trước khi công bố).
- Công bố: chỉ Quản lý công bố khi mọi thành viên đã có điểm; đã công bố thì khóa sửa.
"""

from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models.account import Account, CourseSection, Lecturer, Student
from app.models.enums import GradingMode, PublishStatus, RegistrationType, Role, Status
from app.models.registration import TopicRegistration
from app.repositories.result import ResultRepository
from app.schemas.result import (
    MyResultOut,
    PendingPublicationOut,
    RegistrationGradingOut,
    ScopeItemOut,
    ScopesOut,
    ScoreSubmitIn,
    StatisticsOut,
    StudentResultOut,
    ResultSubmissionOut,
)
from app.services.base import BaseService

DEFAULT_PROJECT_THRESHOLD = Decimal("4.00")


class ResultService(BaseService):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db)
        self.repo = ResultRepository(db)

    # ================= bài nộp & nhận xét =================
    async def list_submissions(
        self, account: Account, registration_id: int
    ) -> list[ResultSubmissionOut]:
        """Xem danh sách bài nộp của 1 hồ sơ (GV phụ trách/GVHD, SV thuộc hồ sơ, hoặc Quản lý)."""
        reg = await self._get_registration(registration_id)

        if account.role == Role.LECTURER:
            lecturer = await self._get_lecturer(account)
            await self._ensure_lecturer_owns_registration(reg, lecturer)
        elif account.role == Role.STUDENT:
            student = await self._get_student(account)
            members = await self.repo.list_registration_students(reg)
            if not any(m.id == student.id for m in members):
                raise ExceptionService.ForbiddenError(
                    "Bạn không thuộc hồ sơ này!",
                    error_code=ErrorCode.NOT_OWNER,
                )

        rows = await self.repo.list_submissions_by_registration(reg.id)
        return [
            ResultSubmissionOut(
                id=sub.id,
                registration_id=sub.registration_id,
                milestone_id=sub.milestone_id,
                milestone_name=ms.milestone_name if ms else None,
                sequence_no=ms.sequence_no if ms else None,
                submitted_by_id=stu.id,
                submitted_by_code=stu.student_code,
                submitted_by_name=stu.full_name,
                original_filename=sub.original_filename,
                submitted_at=sub.submitted_at,
                is_late=sub.is_late,
                feedback=sub.feedback,
                feedback_by_id=lec.id if lec else None,
                feedback_by_name=lec.full_name if lec else None,
                feedback_at=sub.feedback_at,
            )
            for sub, stu, ms, lec in rows
        ]

    async def give_feedback(
        self, account: Account, submission_id: int, feedback: str
    ) -> ResultSubmissionOut:
        """GV phụ trách lớp (Tiểu luận) hoặc GVHD (Đồ án) nhận xét bài nộp."""
        lecturer = await self._get_lecturer(account)
        sub = await self.repo.get_submission(submission_id, lock=True)
        if sub is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy bài nộp!",
                error_code=ErrorCode.SUBMISSION_NOT_FOUND,
            )

        reg = await self._get_registration(sub.registration_id)
        self._ensure_approved(reg)
        await self._ensure_lecturer_owns_registration(reg, lecturer)

        sub.feedback = feedback.strip()
        sub.feedback_by_id = lecturer.id
        sub.feedback_at = self._now()
        await self._commit(sub)

        items = await self.list_submissions(account, reg.id)
        return next(item for item in items if item.id == sub.id)

    # ================= chấm điểm & ngưỡng đạt =================
    async def get_registration_grading(
        self, account: Account, registration_id: int
    ) -> RegistrationGradingOut:
        """Xem bảng điểm hiện tại của 1 hồ sơ đã duyệt (GV của hồ sơ hoặc Quản lý)."""
        reg = await self._get_registration(registration_id)
        self._ensure_approved(reg)

        if account.role == Role.LECTURER:
            lecturer = await self._get_lecturer(account)
            await self._ensure_lecturer_owns_registration(reg, lecturer)

        return await self._build_grading_out(reg)

    async def submit_scores(
        self, account: Account, registration_id: int, body: ScoreSubmitIn
    ) -> RegistrationGradingOut:
        """Nhập hoặc sửa điểm cho hồ sơ (tự xử lý SHARED / INDIVIDUAL / PROJECT)."""
        lecturer = await self._get_lecturer(account)
        reg = await self._get_registration(registration_id, lock=True)
        self._ensure_approved(reg)
        section = await self._ensure_lecturer_owns_registration(reg, lecturer)

        existing = await self.repo.list_results_by_registration(reg.id)
        if any(r.publish_status == PublishStatus.PUBLISHED for r in existing):
            raise ExceptionService.ConflictError(
                "Điểm của hồ sơ này đã công bố, không thể chỉnh sửa!",
                error_code=ErrorCode.SCORE_ALREADY_PUBLISHED,
            )

        students = await self.repo.list_registration_students(reg)
        student_ids = {s.id for s in students}
        score_map = self._resolve_score_map(reg, section, students, student_ids, body)

        now = self._now()
        for student_id, score in score_map.items():
            await self.repo.upsert_result(
                registration_id=reg.id,
                student_id=student_id,
                score=score,
                entered_by_id=lecturer.id,
                entered_at=now,
            )

        await self._commit()
        return await self._build_grading_out(reg)

    async def update_project_threshold(
        self, account: Account, registration_id: int, pass_threshold: Decimal
    ) -> RegistrationGradingOut:
        """GVHD chỉnh ngưỡng đạt cho hồ sơ Đồ án trước khi điểm được công bố."""
        lecturer = await self._get_lecturer(account)
        reg = await self._get_registration(registration_id, lock=True)
        if reg.registration_type != RegistrationType.PROJECT:
            raise ExceptionService.BadRequestError(
                "Chỉ hồ sơ Đồ án mới được chỉnh ngưỡng đạt riêng; Tiểu luận dùng ngưỡng của lớp!",
                error_code=ErrorCode.NOT_PROJECT_REGISTRATION,
            )
        self._ensure_approved(reg)
        await self._ensure_lecturer_owns_registration(reg, lecturer)

        existing = await self.repo.list_results_by_registration(reg.id)
        if any(r.publish_status == PublishStatus.PUBLISHED for r in existing):
            raise ExceptionService.ConflictError(
                "Điểm đã công bố, không thể đổi ngưỡng đạt!",
                error_code=ErrorCode.SCORE_ALREADY_PUBLISHED,
            )

        reg.pass_threshold = pass_threshold
        await self._commit(reg)
        return await self._build_grading_out(reg)

    # ================= công bố điểm & SV xem điểm =================
    async def list_pending_publication(self) -> list[PendingPublicationOut]:
        """Danh sách hồ sơ đã đủ điểm mọi thành viên nhưng chưa công bố hết (Quản lý)."""
        rows = await self.repo.list_pending_publication()
        output: list[PendingPublicationOut] = []
        for reg, section, period, group in rows:
            students = await self.repo.list_registration_students(reg)
            scope_code = section.section_code if section else (period.period_code if period else "")
            scope_name = (
                f"HK{section.semester} {section.academic_year}"
                if section
                else (period.period_name if period else "")
            )
            threshold = (
                section.pass_threshold
                if section
                else (reg.pass_threshold if reg.pass_threshold is not None else DEFAULT_PROJECT_THRESHOLD)
            )
            output.append(
                PendingPublicationOut(
                    registration_id=reg.id,
                    registration_type=reg.registration_type,
                    topic_title=reg.topic_title,
                    scope_code=scope_code,
                    scope_name=scope_name,
                    group_name=group.group_name if group else None,
                    student_count=len(students),
                    pass_threshold=threshold,
                )
            )
        return output

    async def publish_results(
        self, account: Account, registration_id: int
    ) -> RegistrationGradingOut:
        """Quản lý công bố toàn bộ điểm của hồ sơ trong 1 giao dịch."""
        reg = await self._get_registration(registration_id, lock=True)
        self._ensure_approved(reg)

        students = await self.repo.list_registration_students(reg)
        results = await self.repo.list_results_by_registration(reg.id)
        result_ids = {r.student_id for r in results}

        if not students or any(s.id not in result_ids for s in students):
            raise ExceptionService.ConflictError(
                "Chưa nhập đủ điểm cho tất cả thành viên của hồ sơ, chưa thể công bố!",
                error_code=ErrorCode.INCOMPLETE_SCORES,
            )
        if all(r.publish_status == PublishStatus.PUBLISHED for r in results):
            raise ExceptionService.ConflictError(
                "Điểm của hồ sơ này đã được công bố trước đó!",
                error_code=ErrorCode.SCORE_ALREADY_PUBLISHED,
            )

        now = self._now()
        for r in results:
            r.publish_status = PublishStatus.PUBLISHED
            r.published_by_id = account.id
            r.published_at = now

        await self._commit()
        return await self._build_grading_out(reg)

    async def list_my_results(self, account: Account) -> list[MyResultOut]:
        """Sinh viên chỉ xem các dòng điểm đã PUBLISHED của chính mình."""
        student = await self._get_student(account)
        rows = await self.repo.list_student_published_results(student.id)
        items: list[MyResultOut] = []
        for res, reg, section, period in rows:
            threshold = (
                section.pass_threshold
                if section
                else (reg.pass_threshold if reg.pass_threshold is not None else DEFAULT_PROJECT_THRESHOLD)
            )
            scope_code = section.section_code if section else (period.period_code if period else "")
            scope_name = (
                f"Lớp {section.section_code} (HK{section.semester} {section.academic_year})"
                if section
                else (period.period_name if period else "")
            )
            items.append(
                MyResultOut(
                    registration_id=reg.id,
                    registration_type=reg.registration_type,
                    topic_title=reg.topic_title,
                    scope_code=scope_code,
                    scope_name=scope_name,
                    score=res.score,
                    pass_threshold=threshold,
                    is_passed=res.score >= threshold,
                    published_at=res.published_at,
                )
            )
        return items

    # ================= phạm vi & thống kê =================
    async def list_scopes(self, account: Account) -> ScopesOut:
        """Lấy danh sách lớp học phần & đợt Đồ án để đổ vào dropdown thống kê."""
        lecturer_id: int | None = None
        if account.role == Role.LECTURER:
            lecturer_id = (await self._get_lecturer(account)).id

        section_rows = await self.repo.list_sections_for_scopes(lecturer_id=lecturer_id)
        periods = await self.repo.list_all_periods()

        return ScopesOut(
            sections=[
                ScopeItemOut(
                    id=sec.id,
                    registration_type=RegistrationType.ESSAY,
                    code=sec.section_code,
                    name=f"{course.course_name} ({sec.section_code})",
                    semester=sec.semester,
                    academic_year=sec.academic_year,
                )
                for sec, course in section_rows
            ],
            periods=[
                ScopeItemOut(
                    id=p.id,
                    registration_type=RegistrationType.PROJECT,
                    code=p.period_code,
                    name=p.period_name,
                    semester=p.semester,
                    academic_year=p.academic_year,
                )
                for p in periods
            ],
        )

    async def get_statistics(
        self,
        account: Account,
        registration_type: RegistrationType,
        scope_id: int,
    ) -> StatisticsOut:
        """Thống kê số sinh viên đạt / không đạt / chưa chấm theo lớp Tiểu luận hoặc đợt Đồ án."""
        lecturer_id: int | None = None
        if account.role == Role.LECTURER:
            lecturer_id = (await self._get_lecturer(account)).id

        if registration_type == RegistrationType.ESSAY:
            section = await self.repo.get_section(scope_id)
            if section is None:
                raise ExceptionService.NotFoundError(
                    "Không tìm thấy lớp học phần!",
                    error_code=ErrorCode.SECTION_NOT_FOUND,
                )
            if lecturer_id is not None and section.lecturer_id != lecturer_id:
                raise ExceptionService.ForbiddenError(
                    "Bạn không phụ trách lớp học phần này!",
                    error_code=ErrorCode.NOT_SECTION_LECTURER,
                )
            scope_code = section.section_code
            scope_name = f"Lớp {section.section_code} (HK{section.semester} {section.academic_year})"
        else:
            period = await self.repo.get_period(scope_id)
            if period is None:
                raise ExceptionService.NotFoundError(
                    "Không tìm thấy đợt đồ án!",
                    error_code=ErrorCode.PERIOD_NOT_FOUND,
                )
            scope_code = period.period_code
            scope_name = period.period_name

        passed, failed, ungraded = await self.repo.get_statistics(
            registration_type=registration_type,
            scope_id=scope_id,
            lecturer_id=lecturer_id,
        )
        total = passed + failed + ungraded
        pass_rate = round((passed / total) * 100, 2) if total > 0 else 0.0

        return StatisticsOut(
            registration_type=registration_type,
            scope_id=scope_id,
            scope_code=scope_code,
            scope_name=scope_name,
            passed=passed,
            failed=failed,
            ungraded=ungraded,
            total=total,
            pass_rate=pass_rate,
        )

    # ================= hàm nội bộ =================
    def _resolve_score_map(
        self,
        reg: TopicRegistration,
        section: CourseSection | None,
        students: list[Student],
        student_ids: set[int],
        body: ScoreSubmitIn,
    ) -> dict[int, Decimal]:
        """Kiểm tra input điểm khớp chế độ chấm và trả về dict {student_id: score}."""
        if reg.registration_type == RegistrationType.ESSAY and section is not None:
            if section.grading_mode == GradingMode.SHARED:
                if body.shared_score is None:
                    raise ExceptionService.BadRequestError(
                        "Lớp đang ở chế độ chấm chung (SHARED), hãy truyền `shared_score`!",
                        error_code=ErrorCode.INVALID_SCORE_INPUT,
                    )
                return {s.id: body.shared_score for s in students}

            # Chế độ INDIVIDUAL
            if body.shared_score is not None:
                if len(students) == 1:
                    return {students[0].id: body.shared_score}
                raise ExceptionService.BadRequestError(
                    "Lớp đang ở chế độ chấm riêng (INDIVIDUAL), hãy truyền danh sách `scores` từng sinh viên!",
                    error_code=ErrorCode.INVALID_SCORE_INPUT,
                )

            assert body.scores is not None
            score_map: dict[int, Decimal] = {}
            for item in body.scores:
                if item.student_id not in student_ids:
                    raise ExceptionService.BadRequestError(
                        f"Sinh viên id={item.student_id} không thuộc hồ sơ này!",
                        error_code=ErrorCode.INVALID_SCORE_INPUT,
                    )
                if item.student_id in score_map:
                    raise ExceptionService.BadRequestError(
                        f"Trùng lặp student_id={item.student_id} trong danh sách điểm!",
                        error_code=ErrorCode.INVALID_SCORE_INPUT,
                    )
                score_map[item.student_id] = item.score
            return score_map

        # Đồ án (PROJECT): luôn 1 sinh viên
        if body.shared_score is not None:
            return {students[0].id: body.shared_score}

        assert body.scores is not None
        if len(body.scores) != 1 or body.scores[0].student_id != students[0].id:
            raise ExceptionService.BadRequestError(
                "Hồ sơ Đồ án chỉ có 1 sinh viên, hãy truyền đúng `student_id` hoặc dùng `shared_score`!",
                error_code=ErrorCode.INVALID_SCORE_INPUT,
            )
        return {body.scores[0].student_id: body.scores[0].score}

    async def _build_grading_out(self, reg: TopicRegistration) -> RegistrationGradingOut:
        """Gom thông tin hồ sơ, ngưỡng đạt và điểm từng thành viên thành DTO trả cho FE."""
        section = await self.repo.get_section(reg.section_id)
        threshold = (
            section.pass_threshold
            if section
            else (reg.pass_threshold if reg.pass_threshold is not None else DEFAULT_PROJECT_THRESHOLD)
        )
        students = await self.repo.list_registration_students(reg)
        results = await self.repo.list_results_by_registration(reg.id)
        by_student = {r.student_id: r for r in results}

        student_items: list[StudentResultOut] = []
        for s in students:
            r = by_student.get(s.id)
            student_items.append(
                StudentResultOut(
                    student_id=s.id,
                    student_code=s.student_code,
                    full_name=s.full_name,
                    score=r.score if r else None,
                    is_passed=(r.score >= threshold) if r else None,
                    publish_status=r.publish_status if r else None,
                    entered_at=r.entered_at if r else None,
                    published_at=r.published_at if r else None,
                )
            )

        all_graded = bool(students) and all(s.id in by_student for s in students)
        all_published = all_graded and all(
            by_student[s.id].publish_status == PublishStatus.PUBLISHED for s in students
        )

        return RegistrationGradingOut(
            registration_id=reg.id,
            registration_type=reg.registration_type,
            topic_title=reg.topic_title,
            grading_mode=section.grading_mode if section else None,
            pass_threshold=threshold,
            is_published=all_published,
            can_publish=all_graded and not all_published,
            students=student_items,
        )

    @staticmethod
    def _ensure_approved(reg: TopicRegistration) -> None:
        """Chặn thao tác nhận xét/chấm điểm/công bố nếu hồ sơ chưa được duyệt (APPROVED)."""
        if reg.status != Status.APPROVED:
            raise ExceptionService.ConflictError(
                "Chỉ xử lý nhận xét/chấm điểm cho hồ sơ đã được duyệt (APPROVED)!",
                error_code=ErrorCode.INVALID_STATUS,
            )

    async def _ensure_lecturer_owns_registration(
        self, reg: TopicRegistration, lecturer: Lecturer
    ) -> CourseSection | None:
        """Kiểm tra GV có đúng là GV phụ trách lớp (Tiểu luận) hoặc GVHD (Đồ án) của hồ sơ không."""
        if reg.registration_type == RegistrationType.ESSAY:
            section = await self.repo.get_section(reg.section_id)
            if section is None:
                raise ExceptionService.NotFoundError(
                    "Không tìm thấy lớp học phần!",
                    error_code=ErrorCode.SECTION_NOT_FOUND,
                )
            if section.lecturer_id != lecturer.id:
                raise ExceptionService.ForbiddenError(
                    "Bạn không phụ trách lớp học phần này!",
                    error_code=ErrorCode.NOT_SECTION_LECTURER,
                )
            return section

        assignment = await self.repo.get_assignment(reg.assignment_id)
        if assignment is None or assignment.lecturer_id != lecturer.id:
            raise ExceptionService.ForbiddenError(
                "Bạn không phải giảng viên hướng dẫn của đồ án này!",
                error_code=ErrorCode.NOT_SUPERVISOR,
            )
        return None

    async def _get_registration(
        self, registration_id: int, lock: bool = False
    ) -> TopicRegistration:
        """Lấy hồ sơ theo ID, ném 404 REGISTRATION_NOT_FOUND nếu không tồn tại."""
        reg = await self.repo.get_registration(registration_id, lock=lock)
        if reg is None:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy hồ sơ đăng ký!",
                error_code=ErrorCode.REGISTRATION_NOT_FOUND,
            )
        return reg

    async def _get_student(self, account: Account) -> Student:
        """Lấy hồ sơ sinh viên từ account đang đăng nhập, ném 403 NOT_STUDENT nếu không có."""
        student = await self.repo.get_student_by_account(account.id)
        if student is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải sinh viên!",
                error_code=ErrorCode.NOT_STUDENT,
            )
        return student

    async def _get_lecturer(self, account: Account) -> Lecturer:
        """Lấy hồ sơ giảng viên từ account đang đăng nhập, ném 403 NOT_LECTURER nếu không có."""
        lecturer = await self.repo.get_lecturer_by_account(account.id)
        if lecturer is None:
            raise ExceptionService.ForbiddenError(
                "Tài khoản không phải giảng viên!",
                error_code=ErrorCode.NOT_LECTURER,
            )
        return lecturer
