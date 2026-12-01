from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# BE/app/core/config.py → parents[2] = BE/
_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
_BE_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    DATABASE_URL: str
    FE_URL: str
    
    JWT_SECRET: str
    ACCESS_EXPIRE_MINUTES: int = 15
    REFRESH_EXPIRE_DAYS: int = 3
    COOKIE_SECURE: bool = False

    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_MB: int = 20
    ALLOWED_EXTENSIONS: str = "pdf,doc,docx,zip,rar,pptx"



    @property
    def upload_root(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        return p if p.is_absolute() else _BE_ROOT / p

    @property
    def allowed_exts(self) -> set[str]:
        return {e.strip().lower() for e in self.ALLOWED_EXTENSIONS.split(",") if e.strip()}



    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )


# Fail-fast: app không khởi động được nếu .env thiếu biến bắt buộc.
settings = Settings()

