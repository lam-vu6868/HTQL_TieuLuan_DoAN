from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import (
    Course, CourseSection, Lecturer, SectionStudent, Student,
)


class SectionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_student_by_account(self, account_id: int) -> Student | None:
        return await self.db.scalar(
            select(Student).where(Student.account_id == account_id)
        )

    async def get_lecturer_by_account(self, account_id: int) -> Lecturer | None:
        return await self.db.scalar(
            select(Lecturer).where(Lecturer.account_id == account_id)
        )

    async def get_section_detail(
        self, section_id: int
    ) -> tuple[CourseSection, Course, Lecturer] | None:
        stmt = (
            select(CourseSection, Course, Lecturer)
            .join(Course, Course.id == CourseSection.course_id)
            .join(Lecturer, Lecturer.id == CourseSection.lecturer_id)
            .where(CourseSection.id == section_id)
        )
        row = (await self.db.execute(stmt)).first()
        return tuple(row) if row else None

    async def list_for_student(
        self, student_id: int
    ) -> list[tuple[CourseSection, Course, Lecturer]]:
        stmt = (
            select(CourseSection, Course, Lecturer)
            .join(Course, Course.id == CourseSection.course_id)
            .join(Lecturer, Lecturer.id == CourseSection.lecturer_id)
            .join(SectionStudent, SectionStudent.section_id == CourseSection.id)
            .where(SectionStudent.student_id == student_id)
            .order_by(CourseSection.section_code)
        )
        return list((await self.db.execute(stmt)).all())

    async def list_for_lecturer(
        self, lecturer_id: int
    ) -> list[tuple[CourseSection, Course, Lecturer]]:
        stmt = (
            select(CourseSection, Course, Lecturer)
            .join(Course, Course.id == CourseSection.course_id)
            .join(Lecturer, Lecturer.id == CourseSection.lecturer_id)
            .where(CourseSection.lecturer_id == lecturer_id)
            .order_by(CourseSection.section_code)
        )
        return list((await self.db.execute(stmt)).all())