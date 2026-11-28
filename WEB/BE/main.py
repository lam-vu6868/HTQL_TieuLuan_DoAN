from app.core.asyncio_compat import apply_windows_selector_loop
from fastapi import FastAPI  
from app.core.app_exception import AppException, register_exception_handlers
from app.schemas.response import AppResponse

apply_windows_selector_loop()

app = FastAPI(title="HTQL TieuLuan DoAN API")
register_exception_handlers(app=app)

@app.get("/")
async def read_root():
    return AppResponse(
        message="Welcome to backend FastAPI!"
    )
@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    """Kiểm tra service còn sống."""
    return {"status": "ok"}

# =====================================================================
# 2 endpoint test — xoá khi đã có route thật
# =====================================================================

@app.get("/test/success", response_model=AppResponse[dict])
async def test_success():
    """Envelope khi thành công."""
    return AppResponse(data={"message": "Hello from backend", "count": 42})


@app.get("/test/error")
async def test_error():
    """Envelope khi raise AppException."""
    raise AppException(
        status_code=400,
        error_code="TEST_ERROR",
        message="Đây là lỗi test do AppException ném ra",
    )