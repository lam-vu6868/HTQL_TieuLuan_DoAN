"""Repository cho hồ sơ đăng ký đề tài — chỉ truy cập dữ liệu.

Không chứa quy tắc nghiệp vụ (ai được duyệt, thời hạn, trạng thái hợp lệ...).
Không ném lỗi HTTP/AppException — mọi ánh xạ lỗi do Service quyết định.
"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import CourseSection, Lecturer, SectionStudent, Student
from app.models.registration import (
    EssayGroup, GroupMember, ProjectPeriod, TopicRegistration,
)
from app.models.enums import Status

class RegistrationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ================= tài khoản =================
    async def get_student(self, account_id: int) -> Student | None:
        result = await self.db.execute(
            select(Student).where(Student.account_id == account_id)
        )
        return result.scalars().first()

    async def get_lecturer(self, account_id: int) -> Lecturer | None:
        result = await self.db.execute(
            select(Lecturer).where(Lecturer.account_id == account_id)
        )
        return result.scalars().first()

    # ================= phạm vi (lớp / đợt) =================
    async def get_section(self, section_id: int | None) -> CourseSection | None:
        return await self.db.get(CourseSection, section_id) if section_id else None

    async def get_period(self, period_id: int | None) -> ProjectPeriod | None:
        return await self.db.get(ProjectPeriod, period_id) if period_id else None

    # ================= hồ sơ =================
    async def get_registration(
        self, registration_id: int, lock: bool = False
    ) -> TopicRegistration | None:
        # lock=True: SELECT ... FOR UPDATE, tránh hai thao tác đổi trạng thái cùng lúc
        query = select(TopicRegistration).where(
            TopicRegistration.id == registration_id
        )
        if lock:
            query = query.with_for_update()
        return (await self.db.execute(query)).scalars().first()

    async def has_personal_registration(
        self, section_id: int, student_id: int
    ) -> bool:
        result = await self.db.execute(
            select(TopicRegistration.id).where(
                TopicRegistration.section_id == section_id,
                TopicRegistration.submitter_id == student_id,
                TopicRegistration.group_id.is_(None),
            )
        )
        return result.first() is not None

    async def has_group_registration(self, group_id: int) -> bool:
        result = await self.db.execute(
            select(TopicRegistration.id).where(
                TopicRegistration.group_id == group_id
            )
        )
        return result.first() is not None

    # ================= lớp / nhóm =================
    async def is_student_in_section(
        self, section_id: int, student_id: int
    ) -> bool:
        return await self.db.get(SectionStudent, (section_id, student_id)) is not None

    async def find_student_group_in_section(
        self, section_id: int, student_id: int
    ) -> int | None:
        result = await self.db.execute(
            select(GroupMember.group_id).where(
                GroupMember.section_id == section_id,
                GroupMember.student_id == student_id,
            )
        )
        row = result.first()
        return row[0] if row else None

    async def get_group(self, group_id: int) -> EssayGroup | None:
        return await self.db.get(EssayGroup, group_id)

    async def get_group_member(
        self, group_id: int, student_id: int
    ) -> GroupMember | None:
        return await self.db.get(GroupMember, (group_id, student_id))

    async def count_group_members(self, group_id: int) -> int:
        return await self.db.scalar(
            select(func.count()).select_from(GroupMember).where(
                GroupMember.group_id == group_id
            )
        ) or 0

    # ================= ghi (thao tác session thuần) =================
    # ================= danh sách hồ sơ (#8) =================
    async def list_for_student(
        self,
        student_id: int,
        section_id: int | None = None,
        status: Status | None = None,
    ) -> list[tuple[TopicRegistration, Student, EssayGroup | None]]:
        """SV thấy mọi hồ sơ trong các lớp mình học (kể cả của nhóm khác)."""
        stmt = (
            select(TopicRegistration, Student, EssayGroup)
            .join(Student, Student.id == TopicRegistration.submitter_id)
            .outerjoin(EssayGroup, EssayGroup.id == TopicRegistration.group_id)
            .join(SectionStudent, SectionStudent.section_id == TopicRegistration.section_id)
            .where(SectionStudent.student_id == student_id)
        )
        if section_id is not None:
            stmt = stmt.where(TopicRegistration.section_id == section_id)
        if status is not None:
            stmt = stmt.where(TopicRegistration.status == status)
        stmt = stmt.order_by(TopicRegistration.id.desc())
        return list((await self.db.execute(stmt)).all())

    async def list_for_lecturer(
        self,
        lecturer_id: int,
        section_id: int | None = None,
        status: Status | None = None,
    ) -> list[tuple[TopicRegistration, Student, EssayGroup | None]]:
        """GV chỉ thấy hồ sơ trong các lớp mình dạy."""
        stmt = (
            select(TopicRegistration, Student, EssayGroup)
            .join(Student, Student.id == TopicRegistration.submitter_id)
            .outerjoin(EssayGroup, EssayGroup.id == TopicRegistration.group_id)
            .join(CourseSection, CourseSection.id == TopicRegistration.section_id)
            .where(CourseSection.lecturer_id == lecturer_id)
        )
        if section_id is not None:
            stmt = stmt.where(TopicRegistration.section_id == section_id)
        if status is not None:
            stmt = stmt.where(TopicRegistration.status == status)
        stmt = stmt.order_by(TopicRegistration.id.desc())
        return list((await self.db.execute(stmt)).all())
    
    def add(self, reg: TopicRegistration) -> None:
        self.db.add(reg)

    async def flush(self) -> None:
        # Đẩy INSERT xuống DB ngay → vi phạm uq_active_* nổi lên dưới dạng IntegrityError
        await self.db.flush()

    async def commit(self) -> None:
        await self.db.commit()

    async def rollback(self) -> None:
        await self.db.rollback()

    async def refresh(self, reg: TopicRegistration) -> None:
        await self.db.refresh(reg)

