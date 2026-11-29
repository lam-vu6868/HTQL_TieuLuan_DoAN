import hashlib
import secrets


def generate_refresh_token() -> str:
    """Chuỗi ngẫu nhiên đủ mạnh (~64 ký tự). Bản raw chỉ gửi cho client qua cookie."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(raw_token: str) -> str:
    """Hash để lưu DB. Token đã ngẫu nhiên, entropy cao nên SHA-256 là đủ
    (không cần Argon2 như mật khẩu) và tra cứu được trực tiếp bằng `==`."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()