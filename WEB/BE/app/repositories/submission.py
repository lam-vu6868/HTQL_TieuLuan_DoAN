from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.registration import SupervisorAssignment
from app.models.submission import Milestone, Result, Submission


class SubmissionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def add(self, obj) -> None:
        self.db.add(obj)

    async def get_assignment(self, assignment_id: int | None) -> SupervisorAssignment | None:
        return await self.db.get(SupervisorAssignment, assignment_id) if assignment_id else None

    async def get_milestone(self, milestone_id: int) -> Milestone | None:
        return await self.db.get(Milestone, milestone_id)

    async def list_milestones(self, assignment_id: int) -> list[Milestone]:
        stmt = (select(Milestone)
                .where(Milestone.assignment_id == assignment_id)
                .order_by(Milestone.sequence_no))
        return list((await self.db.scalars(stmt)).all())

    async def get_submission(
        self, registration_id: int, milestone_id: int | None
    ) -> Submission | None:
        cond = (Submission.milestone_id.is_(None) if milestone_id is None
                else Submission.milestone_id == milestone_id)
        return await self.db.scalar(
            select(Submission).where(Submission.registration_id == registration_id, cond)
        )

    async def get_submission_by_id(self, submission_id: int) -> Submission | None:
        return await self.db.get(Submission, submission_id)

    async def list_submissions(self, registration_id: int) -> list[Submission]:
        stmt = select(Submission).where(Submission.registration_id == registration_id)
        return list((await self.db.scalars(stmt)).all())

    async def has_result(self, registration_id: int) -> bool:
        found = await self.db.scalar(
            select(Result.registration_id)
            .where(Result.registration_id == registration_id).limit(1)
        )
        return found is not None

