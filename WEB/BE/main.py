from fastapi import FastAPI  
from app.core.config import settings as BackendSetting
from app.core.asyncio_compat import apply_windows_selector_loop
from app.core.app_exception import  register_exception_handlers
from app.schemas.response import AppResponse
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, essay, milestone, project, result, submission



apply_windows_selector_loop()
app = FastAPI(title="HTQL TieuLuan DoAN API")
register_exception_handlers(app=app)

app.add_middleware(
    CORSMiddleware,
    allow_origins= [BackendSetting.FE_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
async def read_root():
    return AppResponse(
        message="Welcome to backend FastAPI!"
    )
@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    """Kiểm tra service còn sống."""
    return {"status": "ok"}

app.include_router(auth.router)
app.include_router(essay.router)
app.include_router(submission.router)
app.include_router(result.router)
app.include_router(milestone.router)
app.include_router(project.router)


