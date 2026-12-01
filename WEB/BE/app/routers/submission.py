from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security.permission import require_role
from app.models import Account, Role
from app.schemas.response import AppResponse
from app.schemas.submission import SubmissionOut, SubmissionSlot
from app.services.submission import SubmissionService

router = APIRouter(prefix="/submissions", tags=["submissions"])


def get_submission_service(db: AsyncSession = Depends(get_db)) -> SubmissionService:
    return SubmissionService(db)


@router.post("", response_model=AppResponse[SubmissionOut])
async def submit_file(
    registration_id: int = Form(...),
    milestone_id: int | None = Form(None),
    file: UploadFile = File(...),
    account: Account = Depends(require_role(Role.STUDENT)),
    service: SubmissionService = Depends(get_submission_service),
):
    sub = await service.submit(account, registration_id, milestone_id, file)
    msg = "Nộp bài trễ hạn thành công" if sub.is_late else "Nộp bài thành công"
    return AppResponse(message=msg, data=SubmissionOut.model_validate(sub))


@router.get("", response_model=AppResponse[list[SubmissionSlot]])
async def list_submission_slots(
    registration_id: int = Query(...),
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: SubmissionService = Depends(get_submission_service),
):
    return AppResponse(data=await service.list_slots(account, registration_id))


@router.get("/{submission_id}/download")
async def download_submission(
    submission_id: int,
    account: Account = Depends(require_role(Role.STUDENT, Role.LECTURER, Role.MANAGER)),
    service: SubmissionService = Depends(get_submission_service),
):
    path, filename = await service.get_download(account, submission_id)
    return FileResponse(path, filename=filename)