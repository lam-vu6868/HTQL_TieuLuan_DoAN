from __future__ import annotations

import json
import os
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen

from dotenv import dotenv_values

BE_DIR = Path(__file__).resolve().parents[1]
WEB_DIR = BE_DIR.parent
WEB_ENV = dotenv_values(WEB_DIR / ".env")
REQUIRED_ENV = (
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "POSTGRES_HOST_PORT",
    "BE_PORT",
)


def _configure_environment() -> str:
    missing = [key for key in REQUIRED_ENV if not WEB_ENV.get(key)]
    if missing:
        raise RuntimeError(f"Thieu bien trong WEB/.env: {', '.join(missing)}")

    database_url = (
        "postgresql+psycopg://"
        f"{quote(WEB_ENV['POSTGRES_USER'], safe='')}:"
        f"{quote(WEB_ENV['POSTGRES_PASSWORD'], safe='')}@"
        f"127.0.0.1:{WEB_ENV['POSTGRES_HOST_PORT']}/"
        f"{quote(WEB_ENV['POSTGRES_DB'], safe='')}"
    )
    os.environ["DATABASE_URL"] = database_url
    os.environ["TEST_BASE_URL"] = f"http://127.0.0.1:{WEB_ENV['BE_PORT']}"
    return os.environ["TEST_BASE_URL"]


BASE_URL = _configure_environment()


def ensure_backend_is_ready() -> None:
    try:
        with urlopen(f"{BASE_URL}/health", timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (URLError, OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            f"Khong ket noi duoc backend Docker tai {BASE_URL}. "
            "Hay chay docker compose up truoc."
        ) from exc

    if response.status != 200 or not isinstance(data, dict) or data.get("status") != "ok":
        raise RuntimeError(f"Backend Docker tai {BASE_URL} chua san sang.")
