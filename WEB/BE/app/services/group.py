from sqlalchemy.ext.asyncio import AsyncSession
from app.core import app_exception as ExceptionService
from app.core.error_code import ErrorCode
from app.models.account import CourseSection, Student
from app.models.registration import EssayGroup, GroupMember
from app.repositories.group import GroupRepository
from app.schemas.group import (
    CandidateOut, GroupCreate, GroupOut, MemberOut,
)
from app.services.base import BaseService


class GroupService(BaseService):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db)
        self.repo = GroupRepository(db)

    # ---------- chức năng chính ----------

    async def create_group(self, account_id: int, data: GroupCreate) -> GroupOut:
        student = await self._get_student(account_id)
        section = await self._get_section(data.section_id)
        if section.max_members <= 1:
            raise ExceptionService.ConflictError(
                "Lớp này làm tiểu luận cá nhân, không tạo nhóm được",
                error_code=ErrorCode.GROUP_NOT_ALLOWED,
            )

        check = await self._check_candidate(section.id, student.id)
        if check is not None:
            raise ExceptionService.ConflictError(check[1], error_code=check[0])

        group = EssayGroup(section_id=section.id, group_name=data.group_name)
        await self.repo.add(group)  # flush để có group.id
        await self.repo.add(
            GroupMember(
                group_id=group.id,
                student_id=student.id,
                section_id=section.id,
                is_leader=True,
            )
        )
        await self._commit(group)
        return await self._build_group_out(group, section)

    async def lookup_candidate(
        self, account_id: int, group_id: int, student_code: str
    ) -> CandidateOut:
        """Trưởng nhóm gõ mã SV -> hiện thông tin + có thêm được không."""
        leader = await self._get_student(account_id)
        group = await self._get_group(group_id)
        self._ensure_leader_sync(await self.repo.get_member(group.id, leader.id))

        target = await self.repo.get_student_by_code(student_code.strip())
        # Không lộ tên sinh viên ngoài lớp
        if not target or not await self.repo.is_student_in_section(
            group.section_id, target.id
        ):
            raise ExceptionService.NotFoundError(
                "Không tìm thấy sinh viên này trong lớp",
                error_code=ErrorCode.STUDENT_NOT_FOUND,
            )

        check = await self._check_candidate(group.section_id, target.id)
        return CandidateOut(
            student_id=target.id,
            student_code=target.student_code,
            full_name=target.full_name,
            addable=check is None,
            reason=check[1] if check else None,
        )

    async def add_member(
        self, account_id: int, group_id: int, student_code: str
    ) -> GroupOut:
        leader = await self._get_student(account_id)
        group = await self._get_group(group_id, lock=True)
        self._ensure_leader_sync(await self.repo.get_member(group.id, leader.id))

        if await self.repo.has_active_group_registration(group.id):
            raise ExceptionService.ConflictError(
                "Nhóm đã gửi hồ sơ, không thể thay đổi thành viên",
                error_code=ErrorCode.GROUP_LOCKED,
            )

        section = await self._get_section(group.section_id)
        target = await self.repo.get_student_by_code(student_code.strip())
        if not target:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy mã sinh viên này",
                error_code=ErrorCode.STUDENT_NOT_FOUND,
            )

        check = await self._check_candidate(section.id, target.id)
        if check is not None:
            raise ExceptionService.ConflictError(check[1], error_code=check[0])

        if await self.repo.count_members(group.id) >= section.max_members:
            raise ExceptionService.ConflictError(
                f"Nhóm đã đủ {section.max_members} thành viên",
                error_code=ErrorCode.GROUP_FULL,
            )

        await self.repo.add(
            GroupMember(
                group_id=group.id,
                student_id=target.id,
                section_id=section.id,
                is_leader=False,
            )
        )
        await self._commit(group)
        return await self._build_group_out(group, section)

    async def get_my_group(self, account_id: int, section_id: int) -> GroupOut | None:
        student = await self._get_student(account_id)
        section = await self._get_section(section_id)
        membership = await self.repo.get_membership(section.id, student.id)
        if not membership:
            return None
        group = await self._get_group(membership.group_id)
        return await self._build_group_out(group, section)

    # ---------- helper ----------

    async def _check_candidate(
        self, section_id: int, student_id: int
    ) -> tuple[ErrorCode, str] | None:
        """Trả (mã lỗi, lý do KHÔNG thể vào nhóm), hoặc None nếu hợp lệ."""
        if not await self.repo.is_student_in_section(section_id, student_id):
            return ErrorCode.NOT_IN_SECTION, "Sinh viên chưa thuộc lớp này"
        if await self.repo.get_membership(section_id, student_id):
            return ErrorCode.ALREADY_IN_GROUP, "Sinh viên đã ở trong một nhóm của lớp này"
        if await self.repo.has_personal_registration(section_id, student_id):
            return (
                ErrorCode.ALREADY_REGISTERED,
                "Sinh viên đã có hồ sơ cá nhân đang xử lý trong lớp này",
            )
        return None

    def _ensure_leader_sync(self, member: GroupMember | None) -> None:
        if not member or not member.is_leader:
            raise ExceptionService.ForbiddenError(
                "Chỉ nhóm trưởng mới được thực hiện thao tác này",
                error_code=ErrorCode.NOT_GROUP_LEADER,
            )

    async def _build_group_out(self, group: EssayGroup, section: CourseSection) -> GroupOut:
        rows = await self.repo.list_members(group.id)
        latest = await self.repo.get_latest_group_registration(group.id)
        locked = await self.repo.has_active_group_registration(group.id)
        return GroupOut(
            id=group.id,
            section_id=group.section_id,
            group_name=group.group_name,
            members=[
                MemberOut(
                    student_id=s.id,
                    student_code=s.student_code,
                    full_name=s.full_name,
                    is_leader=m.is_leader,
                )
                for m, s in rows
            ],
            max_members=section.max_members,
            registration_status=latest.status if latest else None,
            can_edit_members=not locked,
        )

    async def _get_student(self, account_id: int) -> Student:
        student = await self.repo.get_student_by_account(account_id)
        if not student:
            raise ExceptionService.ForbiddenError(
                "Tài khoản này không phải sinh viên",
                error_code=ErrorCode.NOT_STUDENT,
            )
        return student

    async def _get_section(self, section_id: int) -> CourseSection:
        section = await self.repo.get_section(section_id)
        if not section:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy lớp",
                error_code=ErrorCode.SECTION_NOT_FOUND,
            )
        return section

    async def _get_group(self, group_id: int, lock: bool = False) -> EssayGroup:
        group = await self.repo.get_group(group_id, lock=lock)
        if not group:
            raise ExceptionService.NotFoundError(
                "Không tìm thấy nhóm",
                error_code=ErrorCode.GROUP_NOT_FOUND,
            )
        return group