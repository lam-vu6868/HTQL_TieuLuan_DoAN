"""Kịch bản test tự động cho M1 BE (Auth: Login 3 vai trò, /me, Refresh Token Rotation, Logout, RBAC).

Cách chạy (từ thư mục WEB/BE, đã bật venv):
    python tests/test_auth_flow.py
"""

from __future__ import annotations

import json
import os
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.cookies import SimpleCookie
from pathlib import Path

BE_DIR = Path(__file__).resolve().parents[1]
if str(BE_DIR) not in sys.path:
    sys.path.insert(0, str(BE_DIR))

from app.seed import data as seed_data  # noqa: E402

BASE_URL = os.environ.get("TEST_BASE_URL", "https://localhost:8000")
SSL_CTX = ssl._create_unverified_context()


def http_call(
    method: str,
    path: str,
    *,
    token: str | None = None,
    cookie: str | None = None,
    body: dict | None = None,
) -> tuple[int, dict, dict[str, str]]:
    """Gửi HTTP JSON request và trả về (status_code, json_body, headers_lower)."""
    url = f"{BASE_URL}{path}"
    headers = {"Accept": "application/json"}
    payload = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if cookie:
        headers["Cookie"] = cookie
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(url, data=payload, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, (json.loads(raw) if raw else {}), hdrs
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        hdrs = {k.lower(): v for k, v in exc.headers.items()}
        try:
            parsed = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            parsed = {"raw": raw}
        return exc.code, parsed, hdrs


def extract_refresh_cookie(headers: dict[str, str]) -> str | None:
    """Trích giá trị cookie `refresh_token` từ header Set-Cookie."""
    set_cookie = headers.get("set-cookie", "")
    if not set_cookie:
        return None
    jar = SimpleCookie()
    jar.load(set_cookie)
    morsel = jar.get("refresh_token")
    return morsel.value if morsel else None


def is_server_up() -> bool:
    try:
        st, data, _ = http_call("GET", "/health")
        return st == 200 and data.get("status") == "ok"
    except Exception:
        return False


def start_temp_server() -> subprocess.Popen:
    cert_file = BE_DIR / "cert" / "localhost+2.pem"
    key_file = BE_DIR / "cert" / "localhost+2-key.pem"
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "main:app",
        "--host",
        "localhost",
        "--port",
        "8000",
        "--ssl-keyfile",
        str(key_file),
        "--ssl-certfile",
        str(cert_file),
    ]
    proc = subprocess.Popen(
        cmd,
        cwd=str(BE_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    deadline = time.time() + 15
    while time.time() < deadline:
        if proc.poll() is not None:
            output = proc.stdout.read().decode("utf-8", errors="replace") if proc.stdout else ""
            raise RuntimeError(f"Server thoát sớm với mã {proc.returncode}:\n{output}")
        if is_server_up():
            return proc
        time.sleep(0.4)
    proc.terminate()
    raise RuntimeError("Hết thời gian chờ server khởi động tại https://localhost:8000")


def run_all_tests() -> None:
    passed = 0
    failed = 0
    ctx: dict = {}

    def check(name: str, fn):
        nonlocal passed, failed
        try:
            detail = fn()
            passed += 1
            suffix = f" ({detail})" if detail else ""
            print(f"  [PASS] {name}{suffix}")
        except AssertionError as exc:
            failed += 1
            print(f"  [FAIL] {name} -> {exc}")
        except Exception as exc:
            failed += 1
            print(f"  [ERROR] {name} -> {type(exc).__name__}: {exc}")

    print("\n=== BAT DAU TEST M1 (AUTH, REFRESH ROTATION, LOGOUT, RBAC) ===")

    # 1. Root & Health
    def t1():
        st1, r1, _ = http_call("GET", "/")
        st2, r2, _ = http_call("GET", "/health")
        assert st1 == 200 and r1.get("success") is True, f"{st1} {r1}"
        assert st2 == 200 and r2 == {"status": "ok"}, f"{st2} {r2}"
        return "/ & /health OK"

    check("1. GET / va GET /health", t1)

    # 2. Login sai email -> 401 INVALID_CREDENTIALS
    def t2():
        st, res, _ = http_call(
            "POST",
            "/auth/login",
            body={"email": "khongtontai@bdu.edu.vn", "password": seed_data.DEFAULT_PASSWORD},
        )
        assert st == 401 and res.get("error_code") == "INVALID_CREDENTIALS", f"{st} {res}"
        return "401 INVALID_CREDENTIALS"

    check("2. POST /auth/login sai email -> INVALID_CREDENTIALS", t2)

    # 3. Login sai mật khẩu -> 401 INVALID_CREDENTIALS
    def t3():
        st, res, _ = http_call(
            "POST",
            "/auth/login",
            body={"email": "admin@bdu.edu.vn", "password": "WrongPassword!"},
        )
        assert st == 401 and res.get("error_code") == "INVALID_CREDENTIALS", f"{st} {res}"
        return "401 INVALID_CREDENTIALS"

    check("3. POST /auth/login sai mat khau -> INVALID_CREDENTIALS", t3)

    # 4. Login thiếu trường -> 422
    def t4():
        st, _, _ = http_call("POST", "/auth/login", body={"email": "admin@bdu.edu.vn"})
        assert st == 422, f"Kỳ vọng 422, nhận {st}"
        return "422 Validation Error"

    check("4. POST /auth/login thieu password -> 422", t4)

    # 5. Login thành công 3 vai trò + nhận HttpOnly refresh cookie
    def t5():
        for key, email, expected_role in [
            ("admin", "admin@bdu.edu.vn", "MANAGER"),
            ("gv01", "gv01@bdu.edu.vn", "LECTURER"),
            ("sv01", "sv01@student.bdu.edu.vn", "STUDENT"),
        ]:
            st, res, hdrs = http_call(
                "POST",
                "/auth/login",
                body={"email": email, "password": seed_data.DEFAULT_PASSWORD},
            )
            assert st == 200 and res["data"]["account"]["role"] == expected_role, f"{st} {res}"
            refresh_val = extract_refresh_cookie(hdrs)
            assert refresh_val and "httponly" in hdrs.get("set-cookie", "").lower(), f"{hdrs}"
            ctx[f"{key}_token"] = res["data"]["access_token"]
            ctx[f"{key}_refresh"] = refresh_val
        return "MANAGER, LECTURER, STUDENT + HttpOnly cookie"

    check("5. POST /auth/login thanh cong ca 3 vai tro", t5)

    # 6. /auth/me thiếu token & token giả -> 401
    def t6():
        st1, _, _ = http_call("GET", "/auth/me")
        st2, _, _ = http_call("GET", "/auth/me", token="invalid.jwt.token")
        assert st1 == 401 and st2 == 401, f"st1={st1}, st2={st2}"
        return "401 / 401"

    check("6. GET /auth/me thieu token & token gia -> 401", t6)

    # 7. /auth/me token hợp lệ -> 200
    def t7():
        st, res, _ = http_call("GET", "/auth/me", token=ctx["admin_token"])
        assert st == 200 and res["data"]["email"] == "admin@bdu.edu.vn" and res["data"]["role"] == "MANAGER"
        return "admin@bdu.edu.vn (MANAGER)"

    check("7. GET /auth/me token hop le -> 200", t7)

    # 8. /auth/refresh thiếu cookie & cookie rác -> 401 INVALID_REFRESH_TOKEN
    def t8():
        st1, r1, _ = http_call("POST", "/auth/refresh")
        st2, r2, _ = http_call("POST", "/auth/refresh", cookie="refresh_token=fake_token_123")
        assert st1 == 401 and r1.get("error_code") == "INVALID_REFRESH_TOKEN", f"{st1} {r1}"
        assert st2 == 401 and r2.get("error_code") == "INVALID_REFRESH_TOKEN", f"{st2} {r2}"
        return "401 INVALID_REFRESH_TOKEN"

    check("8. POST /auth/refresh thieu cookie & cookie rac -> INVALID_REFRESH_TOKEN", t8)

    # 9. /auth/refresh hợp lệ -> cấp cặp mới (rotation)
    def t9():
        old_refresh = ctx["sv01_refresh"]
        st, res, hdrs = http_call("POST", "/auth/refresh", cookie=f"refresh_token={old_refresh}")
        assert st == 200 and res["data"]["access_token"], f"{st} {res}"
        new_refresh = extract_refresh_cookie(hdrs)
        assert new_refresh and new_refresh != old_refresh, "Phải cấp refresh_token mới khác cũ"
        ctx["sv01_old_refresh"] = old_refresh
        ctx["sv01_new_refresh"] = new_refresh
        return "rotated -> new access & refresh token"

    check("9. POST /auth/refresh hop le -> cap cap token moi (rotation)", t9)

    # 10. Dùng lại refresh_token CŨ sau khi đã rotate -> 401 INVALID_REFRESH_TOKEN
    def t10():
        st, res, _ = http_call("POST", "/auth/refresh", cookie=f"refresh_token={ctx['sv01_old_refresh']}")
        assert st == 401 and res.get("error_code") == "INVALID_REFRESH_TOKEN", f"{st} {res}"
        return "401 INVALID_REFRESH_TOKEN (da thu hoi)"

    check("10. Dung lai refresh_token cu sau rotation -> INVALID_REFRESH_TOKEN", t10)

    # 11. /auth/logout thu hồi refresh_token mới + idempotent khi gọi lại
    def t11():
        st1, r1, _ = http_call("POST", "/auth/logout", cookie=f"refresh_token={ctx['sv01_new_refresh']}")
        assert st1 == 200 and r1.get("success") is True, f"{st1} {r1}"
        # Dùng token vừa logout để refresh -> phải bị chặn 401
        st2, r2, _ = http_call("POST", "/auth/refresh", cookie=f"refresh_token={ctx['sv01_new_refresh']}")
        assert st2 == 401 and r2.get("error_code") == "INVALID_REFRESH_TOKEN", f"{st2} {r2}"
        # Gọi logout không có cookie (idempotent) -> vẫn 200
        st3, r3, _ = http_call("POST", "/auth/logout")
        assert st3 == 200 and r3.get("success") is True, f"{st3} {r3}"
        return "revoked & idempotent OK"

    check("11. POST /auth/logout thu hoi token & idempotent", t11)

    # 12. Kiểm tra phân quyền RBAC chéo giữa 3 vai trò -> đều 403
    def t12():
        st_stu, _, _ = http_call("GET", "/results/pending-publication", token=ctx["sv01_token"])
        st_lec, _, _ = http_call("GET", "/results/me", token=ctx["gv01_token"])
        st_mgr, _, _ = http_call("POST", "/essay/groups", token=ctx["admin_token"], body={"section_id": 1, "group_name": "X"})
        assert st_stu == 403 and st_lec == 403 and st_mgr == 403, f"stu={st_stu}, lec={st_lec}, mgr={st_mgr}"
        return "STUDENT/LECTURER/MANAGER -> 403"

    check("12. Phan quyen RBAC cheo 3 vai tro -> 403 Forbidden", t12)

    print(f"\n=== KET QUA M1: {passed} PASS / {failed} FAIL ===\n")
    if failed > 0:
        sys.exit(1)


def main() -> None:
    proc: subprocess.Popen | None = None
    try:
        if is_server_up():
            print(f"[INFO] Phat hien server dang chay tai {BASE_URL}")
        else:
            print(f"[INFO] Chua thay server, dang tu khoi dong uvicorn tai {BASE_URL}...")
            proc = start_temp_server()
            print("[INFO] Server da san sang!")

        run_all_tests()
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            print("[INFO] Da tat server tam thoi.")


if __name__ == "__main__":
    main()
