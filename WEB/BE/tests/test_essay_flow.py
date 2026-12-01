"""Kịch bản test tự động cho luồng Auth + Tiểu luận (M3 BE) theo Docs/08-kich-ban-test-tieu-luan-be.md.

Cách chạy (từ thư mục WEB/BE, đã bật venv):
    python tests/test_essay_flow.py

Tính năng:
- Tự kiểm tra server tại https://localhost:8000; nếu chưa bật sẽ tự khởi động uvicorn tạm thời rồi tắt sau khi test xong.
- Tự khôi phục hồ sơ mẫu của SV004 về trạng thái PENDING trước & sau khi chạy để test lặp lại được nhiều lần mà không làm bẩn DB.
"""

from __future__ import annotations

import asyncio
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# Thêm WEB/BE vào sys.path để import được app.*
BE_DIR = Path(__file__).resolve().parents[1]
if str(BE_DIR) not in sys.path:
    sys.path.insert(0, str(BE_DIR))

from app.core.asyncio_compat import apply_windows_selector_loop

apply_windows_selector_loop()

from sqlalchemy import select  # noqa: E402

from app.core.database import AsyncSessionLocal, engine  # noqa: E402
from app.models.account import CourseSection, Student  # noqa: E402
from app.models.enums import RegistrationType, Status  # noqa: E402
from app.models.registration import TopicRegistration  # noqa: E402
from app.seed import data as seed_data  # noqa: E402

BASE_URL = os.environ.get("TEST_BASE_URL", "https://localhost:8000")
SSL_CTX = ssl._create_unverified_context()


def http_request(
    method: str,
    path: str,
    *,
    token: str | None = None,
    body: dict | None = None,
) -> tuple[int, dict]:
    """Gửi HTTP JSON request bằng thư viện chuẩn (không cần cài thêm httpx/requests)."""
    url = f"{BASE_URL}{path}"
    headers = {"Accept": "application/json"}
    payload = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        headers["Content-Type"] = "application/json"
        payload = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(url, data=payload, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            parsed = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            parsed = {"raw": raw}
        return exc.code, parsed


def is_server_up() -> bool:
    try:
        status, data = http_request("GET", "/health")
        return status == 200 and data.get("status") == "ok"
    except Exception:
        return False


def start_temp_server() -> subprocess.Popen:
    """Khởi động uvicorn tạm thời trên https://localhost:8000 bằng cert có sẵn."""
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


async def reset_sv004_essay_registration() -> None:
    """Đưa hồ sơ Tiểu luận mẫu của SV004 về trạng thái PENDING ban đầu của seed."""
    seed_item = next(r for r in seed_data.ESSAY_REGISTRATIONS if r["key"] == "essay_sv004")
    async with AsyncSessionLocal() as db:
        sv04 = await db.scalar(select(Student).where(Student.student_code == "SV004"))
        sec1 = await db.scalar(select(CourseSection).where(CourseSection.section_code == "ITE401-01"))
        if not sv04 or not sec1:
            raise RuntimeError("Chưa có dữ liệu seed (SV004 / ITE401-01). Hãy chạy `python seed.py` trước.")
        reg = await db.scalar(
            select(TopicRegistration).where(
                TopicRegistration.registration_type == RegistrationType.ESSAY,
                TopicRegistration.section_id == sec1.id,
                TopicRegistration.submitter_id == sv04.id,
            )
        )
        if not reg:
            raise RuntimeError("Không tìm thấy hồ sơ essay_sv004. Hãy chạy `python seed.py` trước.")
        reg.topic_title = seed_item["topic_title"]
        reg.description = seed_item["description"]
        reg.status = Status.PENDING
        reg.submit_count = 1
        reg.reviewer_id = None
        reg.reviewed_at = None
        reg.rejection_reason = None
        await db.commit()
    await engine.dispose()


def login(email: str, password: str = seed_data.DEFAULT_PASSWORD) -> str:
    status, res = http_request("POST", "/auth/login", body={"email": email, "password": password})
    assert status == 200 and res.get("success") is True, f"Login thất bại cho {email}: {status} {res}"
    return res["data"]["access_token"]


def run_all_tests() -> None:
    passed = 0
    failed = 0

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

    ctx: dict = {}

    print("\n=== BAT DAU TEST LUONG TIEU LUAN (12 BUOC - Docs/08) ===")

    # 0. Health check
    def t0():
        status, res = http_request("GET", "/health")
        assert status == 200 and res == {"status": "ok"}, f"{status} {res}"
        return "status=ok"

    check("0. GET /health", t0)

    # 1. Login sv01 + /auth/me
    def t1():
        ctx["sv01"] = login("sv01@student.bdu.edu.vn")
        status, res = http_request("GET", "/auth/me", token=ctx["sv01"])
        assert status == 200 and res["data"]["email"] == "sv01@student.bdu.edu.vn", f"{status} {res}"
        return "token OK"

    check("1. Login sv01 & GET /auth/me", t1)

    # 2. GET /essay/sections (sv01)
    def t2():
        status, res = http_request("GET", "/essay/sections", token=ctx["sv01"])
        assert status == 200 and res["success"] is True, f"{status} {res}"
        sec = next((s for s in res["data"] if s["section_code"] == "ITE401-01"), None)
        assert sec is not None, f"Không thấy ITE401-01 trong {res['data']}"
        assert sec["is_registration_open"] is True, f"is_registration_open={sec['is_registration_open']}"
        ctx["sec1_id"] = sec["id"]
        return f"ITE401-01 id={sec['id']}, open=True"

    check("2. GET /essay/sections (sv01 -> ITE401-01 dang mo)", t2)

    # 3. GET /essay/groups/me?section_id=...
    def t3():
        status, res = http_request("GET", f"/essay/groups/me?section_id={ctx['sec1_id']}", token=ctx["sv01"])
        assert status == 200 and res["data"] is not None, f"{status} {res}"
        assert res["data"]["group_name"] == "Nhóm 1", f"group_name={res['data']['group_name']}"
        ctx["group1_id"] = res["data"]["id"]
        return f"group_id={ctx['group1_id']}, Nhom 1"

    check("3. GET /essay/groups/me (sv01 -> Nhom 1)", t3)

    # 4. POST /essay/groups (sv01) -> ALREADY_IN_GROUP
    def t4():
        status, res = http_request(
            "POST",
            "/essay/groups",
            token=ctx["sv01"],
            body={"section_id": ctx["sec1_id"], "group_name": "Nhóm test trùng"},
        )
        assert status == 409 and res.get("error_code") == "ALREADY_IN_GROUP", f"{status} {res}"
        return "409 ALREADY_IN_GROUP"

    check("4. POST /essay/groups khi da o nhom -> ALREADY_IN_GROUP", t4)

    # 5. sv05 -> ITE401-02 closed -> REGISTRATION_CLOSED
    def t5():
        ctx["sv05"] = login("sv05@student.bdu.edu.vn")
        status, res = http_request("GET", "/essay/sections", token=ctx["sv05"])
        assert status == 200, f"{status} {res}"
        sec2 = next((s for s in res["data"] if s["section_code"] == "ITE401-02"), None)
        assert sec2 is not None and sec2["is_registration_open"] is False, f"{sec2}"
        status2, res2 = http_request(
            "POST",
            "/essay/registrations",
            token=ctx["sv05"],
            body={
                "section_id": sec2["id"],
                "topic_title": "Đề tài quá hạn",
                "description": "Test nộp sau hạn đăng ký",
            },
        )
        assert status2 in (400, 403) and res2.get("error_code") == "REGISTRATION_CLOSED", f"{status2} {res2}"
        return f"{status2} REGISTRATION_CLOSED"

    check("5. sv05 dang ky lop het han ITE401-02 -> REGISTRATION_CLOSED", t5)

    # 6. sv01 -> POST /essay/registrations -> ALREADY_REGISTERED
    def t6():
        status, res = http_request(
            "POST",
            "/essay/registrations",
            token=ctx["sv01"],
            body={
                "section_id": ctx["sec1_id"],
                "topic_title": "Đề tài gửi trùng",
                "description": "Nhóm 1 đã được duyệt",
            },
        )
        assert status == 409 and res.get("error_code") == "ALREADY_REGISTERED", f"{status} {res}"
        return "409 ALREADY_REGISTERED"

    check("6. sv01 gui ho so khi nhom da duoc duyet -> ALREADY_REGISTERED", t6)

    # 7. gv01 -> GET /essay/registrations?status=PENDING -> thay SV004
    def t7():
        ctx["gv01"] = login("gv01@bdu.edu.vn")
        status, res = http_request("GET", "/essay/registrations?status=PENDING", token=ctx["gv01"])
        assert status == 200 and res["success"] is True, f"{status} {res}"
        sv04_reg = next(
            (r for r in res["data"] if r["submitter"]["student_code"] == "SV004"),
            None,
        )
        assert sv04_reg is not None, f"Không thấy hồ sơ PENDING của SV004 trong {res['data']}"
        ctx["sv04_reg_id"] = sv04_reg["id"]
        return f"reg_id={ctx['sv04_reg_id']}"

    check("7. gv01 xem danh sach PENDING -> thay ho so SV004", t7)

    # 12a (chay luc ho so dang PENDING): gv02 duyet ho so lop GV001 -> NOT_SECTION_LECTURER
    def t12a():
        ctx["gv02"] = login("gv02@bdu.edu.vn")
        status, res = http_request(
            "POST",
            f"/essay/registrations/{ctx['sv04_reg_id']}/review",
            token=ctx["gv02"],
            body={"decision": "APPROVED"},
        )
        assert status == 403 and res.get("error_code") == "NOT_SECTION_LECTURER", f"{status} {res}"
        return "403 NOT_SECTION_LECTURER"

    check("12a. gv02 duyet ho so lop GV001 -> NOT_SECTION_LECTURER", t12a)

    # 12c: gv01 REJECTED thieu reason -> 422
    def t12c():
        status, res = http_request(
            "POST",
            f"/essay/registrations/{ctx['sv04_reg_id']}/review",
            token=ctx["gv01"],
            body={"decision": "REJECTED"},
        )
        assert status == 422, f"Kỳ vọng 422, nhận {status} {res}"
        return "422 Validation Error"

    check("12c. gv01 REJECTED thieu reason -> Pydantic 422", t12c)

    # 8. gv01 tu choi ho so SV004
    def t8():
        status, res = http_request(
            "POST",
            f"/essay/registrations/{ctx['sv04_reg_id']}/review",
            token=ctx["gv01"],
            body={"decision": "REJECTED", "reason": "Cần bổ sung"},
        )
        assert status == 200 and res["data"]["status"] == "REJECTED", f"{status} {res}"
        assert res["data"]["rejection_reason"] == "Cần bổ sung", f"{res['data']}"
        return "status=REJECTED"

    check("8. gv01 REJECTED ho so SV004 kem ly do", t8)

    # 9. sv04 xem danh sach ho so -> can_resubmit=True
    def t9():
        ctx["sv04"] = login("sv04@student.bdu.edu.vn")
        status, res = http_request("GET", "/essay/registrations", token=ctx["sv04"])
        assert status == 200, f"{status} {res}"
        reg = next((r for r in res["data"] if r["id"] == ctx["sv04_reg_id"]), None)
        assert reg is not None and reg["can_resubmit"] is True, f"{reg}"
        return "can_resubmit=True"

    check("9. sv04 xem ho so bi tu choi -> can_resubmit=True", t9)

    # 10. sv04 sua & gui lai -> PENDING, submit_count=2
    def t10():
        status, res = http_request(
            "PUT",
            f"/essay/registrations/{ctx['sv04_reg_id']}",
            token=ctx["sv04"],
            body={
                "topic_title": "Các mẫu thiết kế Creational trong Python (đã bổ sung)",
                "description": "Bổ sung ví dụ thực tế Factory, Builder, Singleton và UML.",
            },
        )
        assert status == 200 and res["data"]["status"] == "PENDING", f"{status} {res}"
        assert res["data"]["submit_count"] == 2, f"submit_count={res['data']['submit_count']}"
        return "status=PENDING, submit_count=2"

    check("10. sv04 PUT gui lai ho so -> PENDING", t10)

    # 11. gv01 duyet ho so SV004 -> APPROVED
    def t11():
        status, res = http_request(
            "POST",
            f"/essay/registrations/{ctx['sv04_reg_id']}/review",
            token=ctx["gv01"],
            body={"decision": "APPROVED"},
        )
        assert status == 200 and res["data"]["status"] == "APPROVED", f"{status} {res}"
        return "status=APPROVED"

    check("11. gv01 APPROVED ho so SV004", t11)

    # 12b: sv02 (thanh vien thuong Nhom 1) them thanh vien -> NOT_GROUP_LEADER
    def t12b():
        ctx["sv02"] = login("sv02@student.bdu.edu.vn")
        status, res = http_request(
            "POST",
            f"/essay/groups/{ctx['group1_id']}/members",
            token=ctx["sv02"],
            body={"student_code": "SV006"},
        )
        assert status == 403 and res.get("error_code") == "NOT_GROUP_LEADER", f"{status} {res}"
        return "403 NOT_GROUP_LEADER"

    check("12b. sv02 khong phai nhom truong them thanh vien -> NOT_GROUP_LEADER", t12b)

    print(f"\n=== KET QUA: {passed} PASS / {failed} FAIL ===\n")
    if failed > 0:
        sys.exit(1)


def main() -> None:
    proc: subprocess.Popen | None = None
    try:
        asyncio.run(reset_sv004_essay_registration())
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
        try:
            asyncio.run(reset_sv004_essay_registration())
            print("[INFO] Da khoi phuc du lieu mau SV004 ve trang thai PENDING.")
        except Exception as exc:
            print(f"[WARN] Khong the khoi phuc SV004: {exc}")


if __name__ == "__main__":
    main()
