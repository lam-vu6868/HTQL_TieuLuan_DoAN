from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import CourseSection, SectionStudent, Student
from app.models.enums import Status
from app.models.registration import EssayGroup, GroupMember, TopicRegistration

ACTIVE_STATUSES = (Status.PENDING, Status.APPROVED)


class GroupRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, obj) -> None:
        self.db.add(obj)
        await self.db.flush()

    async def get_student_by_account(self, account_id: int) -> Student | None:
        return await self.db.scalar(
            select(Student).where(Student.account_id == account_id)
        )

    async def get_student_by_code(self, student_code: str) -> Student | None:
        return await self.db.scalar(
            select(Student).where(Student.student_code == student_code)
        )

    async def get_section(self, section_id: int) -> CourseSection | None:
        return await self.db.get(CourseSection, section_id)

    async def get_group(self, group_id: int, lock: bool = False) -> EssayGroup | None:
        stmt = select(EssayGroup).where(EssayGroup.id == group_id)
        if lock:
            stmt = stmt.with_for_update()  # khóa hàng nhóm để kiểm size không bị đua
        return await self.db.scalar(stmt)

    async def is_student_in_section(self, section_id: int, student_id: int) -> bool:
        return await self.db.get(SectionStudent, (section_id, student_id)) is not None

    async def get_membership(self, section_id: int, student_id: int) -> GroupMember | None:
        """Nhóm hiện tại của sinh viên trong lớp (nếu có)."""
        return await self.db.scalar(
            select(GroupMember).where(
                GroupMember.section_id == section_id,
                GroupMember.student_id == student_id,
            )
        )

    async def get_member(self, group_id: int, student_id: int) -> GroupMember | None:
        return await self.db.get(GroupMember, (group_id, student_id))

    async def list_members(self, group_id: int) -> list[tuple[GroupMember, Student]]:
        stmt = (
            select(GroupMember, Student)
            .join(Student, Student.id == GroupMember.student_id)
            .where(GroupMember.group_id == group_id)
            .order_by(GroupMember.is_leader.desc(), Student.student_code)
        )
        return list((await self.db.execute(stmt)).all())

    async def count_members(self, group_id: int) -> int:
        total = await self.db.scalar(
            select(func.count())
            .select_from(GroupMember)
            .where(GroupMember.group_id == group_id)
        )
        return total or 0

    async def has_personal_registration(self, section_id: int, student_id: int) -> bool:
        found = await self.db.scalar(
            select(TopicRegistration.id)
            .where(
                TopicRegistration.section_id == section_id,
                TopicRegistration.group_id.is_(None),
                TopicRegistration.submitter_id == student_id,
                TopicRegistration.status.in_(ACTIVE_STATUSES),
            )
            .limit(1)
        )
        return found is not None

    async def get_latest_group_registration(self, group_id: int) -> TopicRegistration | None:
        return await self.db.scalar(
            select(TopicRegistration)
            .where(TopicRegistration.group_id == group_id)
            .order_by(TopicRegistration.id.desc())
            .limit(1)
        )

    async def has_active_group_registration(self, group_id: int) -> bool:
        found = await self.db.scalar(
            select(TopicRegistration.id)
            .where(
                TopicRegistration.group_id == group_id,
                TopicRegistration.status.in_(ACTIVE_STATUSES),
            )
            .limit(1)
        )
        return found is not None

