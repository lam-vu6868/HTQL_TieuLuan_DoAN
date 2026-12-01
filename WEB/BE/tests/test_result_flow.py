"""Kịch bản test tự động cho M6 BE (Nhận xét, chấm điểm, ngưỡng đạt, công bố & thống kê).

Cách chạy (từ thư mục WEB/BE, đã bật venv):
    python tests/test_result_flow.py

Tính năng:
- Tự phát hiện server tại https://localhost:8000; nếu chưa bật sẽ tự khởi động uvicorn tạm thời.
- Tự khôi phục dữ liệu mẫu (`essay_group1`, `project_sv005`, `de_cuong_sv005.pdf`) trước & sau khi chạy
  để chạy lặp lại thoải mái mà không làm bẩn DB.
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
from decimal import Decimal
from pathlib import Path

BE_DIR = Path(__file__).resolve().parents[1]
if str(BE_DIR) not in sys.path:
    sys.path.insert(0, str(BE_DIR))

from app.core.asyncio_compat import apply_windows_selector_loop

apply_windows_selector_loop()

from sqlalchemy import delete, select  # noqa: E402

from app.core.database import AsyncSessionLocal, engine  # noqa: E402
from app.models.account import CourseSection, Student  # noqa: E402
from app.models.enums import PublishStatus, RegistrationType  # noqa: E402
from app.models.registration import ProjectPeriod, TopicRegistration  # noqa: E402
from app.models.submission import Result, Submission  # noqa: E402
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
    """Gửi HTTP JSON request bằng thư viện chuẩn Python."""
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


async def load_and_reset_seed_state() -> dict[str, int]:
    """Khôi phục trạng thái seed cho dữ liệu M6 và trả về các ID cần dùng để test."""
    async with AsyncSessionLocal() as db:
        sv01 = await db.scalar(select(Student).where(Student.student_code == "SV001"))
        sv05 = await db.scalar(select(Student).where(Student.student_code == "SV005"))
        sec1 = await db.scalar(select(CourseSection).where(CourseSection.section_code == "ITE401-01"))
        period1 = await db.scalar(select(ProjectPeriod).where(ProjectPeriod.period_code == "DA-2026-1"))
        if not all([sv01, sv05, sec1, period1]):
            raise RuntimeError("Thiếu dữ liệu seed. Hãy chạy `python seed.py` trước.")

        essay_group1 = await db.scalar(
            select(TopicRegistration).where(
                TopicRegistration.registration_type == RegistrationType.ESSAY,
                TopicRegistration.section_id == sec1.id,
                TopicRegistration.submitter_id == sv01.id,
            )
        )
        project_sv005 = await db.scalar(
            select(TopicRegistration).where(
                TopicRegistration.registration_type == RegistrationType.PROJECT,
                TopicRegistration.period_id == period1.id,
                TopicRegistration.submitter_id == sv05.id,
            )
        )
        if not essay_group1 or not project_sv005:
            raise RuntimeError("Thiếu hồ sơ mẫu essay_group1 hoặc project_sv005.")

        # 1. Reset điểm nhóm 1 về 8.50, UNPUBLISHED
        essay_results = (
            await db.scalars(select(Result).where(Result.registration_id == essay_group1.id))
        ).all()
        for r in essay_results:
            r.score = Decimal("8.50")
            r.publish_status = PublishStatus.UNPUBLISHED
            r.published_by_id = None
            r.published_at = None

        # 2. Reset project_sv005: xóa điểm, ngưỡng đạt về None, nhận xét bài nộp về None
        await db.execute(delete(Result).where(Result.registration_id == project_sv005.id))
        project_sv005.pass_threshold = None

        sub_sv005 = await db.scalar(
            select(Submission).where(Submission.registration_id == project_sv005.id)
        )
        if not sub_sv005:
            raise RuntimeError("Thiếu bài nộp mẫu của project_sv005.")
        sub_sv005.feedback = None
        sub_sv005.feedback_by_id = None
        sub_sv005.feedback_at = None

        await db.commit()
        ids = {
            "sec1_id": sec1.id,
            "period1_id": period1.id,
            "essay_group1_id": essay_group1.id,
            "project_sv005_id": project_sv005.id,
            "sub_sv005_id": sub_sv005.id,
        }
    await engine.dispose()
    return ids


def login(email: str, password: str = seed_data.DEFAULT_PASSWORD) -> str:
    status, res = http_request("POST", "/auth/login", body={"email": email, "password": password})
    assert status == 200 and res.get("success") is True, f"Login thất bại cho {email}: {status} {res}"
    return res["data"]["access_token"]


def run_all_tests(ids: dict[str, int]) -> None:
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

    tokens = {
        "admin": login("admin@bdu.edu.vn"),
        "gv01": login("gv01@bdu.edu.vn"),
        "gv02": login("gv02@bdu.edu.vn"),
        "sv05": login("sv05@student.bdu.edu.vn"),
    }

    print("\n=== BAT DAU TEST M6 (NHAN XET, CHAM DIEM, CONG BO, THONG KE) ===")

    # 1. Xem bài nộp của project_sv005 (GV002)
    def t1():
        st, res = http_request(
            "GET", f"/results/submissions?registration_id={ids['project_sv005_id']}", token=tokens["gv02"]
        )
        assert st == 200 and len(res["data"]) == 1, f"{st} {res}"
        sub = res["data"][0]
        assert sub["is_late"] is True and sub["feedback"] is None, f"{sub}"
        assert "file_path" not in sub, "Không được lộ file_path nội bộ!"
        return f"sub_id={sub['id']}, is_late=True"

    check("1. GET /results/submissions (gv02 xem bai nop SV005)", t1)

    # 2. GV001 (không phải GVHD) nhận xét bài SV005 -> 403 NOT_SUPERVISOR
    def t2():
        st, res = http_request(
            "PUT",
            f"/results/submissions/{ids['sub_sv005_id']}/feedback",
            token=tokens["gv01"],
            body={"feedback": "Nhận xét trái phép"},
        )
        assert st == 403 and res.get("error_code") == "NOT_SUPERVISOR", f"{st} {res}"
        return "403 NOT_SUPERVISOR"

    check("2. PUT feedback sai GVHD -> NOT_SUPERVISOR", t2)

    # 3. GV002 (đúng GVHD) nhận xét bài SV005 -> OK
    def t3():
        st, res = http_request(
            "PUT",
            f"/results/submissions/{ids['sub_sv005_id']}/feedback",
            token=tokens["gv02"],
            body={"feedback": "Đề cương nộp trễ nhưng nội dung khá tốt."},
        )
        assert st == 200 and res["data"]["feedback"] == "Đề cương nộp trễ nhưng nội dung khá tốt.", f"{st} {res}"
        return "feedback saved"

    check("3. PUT feedback dung GVHD -> OK", t3)

    # 4. Xem bảng điểm project_sv005 khi chưa chấm -> can_publish=False
    def t4():
        st, res = http_request(
            "GET", f"/results/registrations/{ids['project_sv005_id']}", token=tokens["gv02"]
        )
        assert st == 200 and res["data"]["can_publish"] is False, f"{st} {res}"
        assert res["data"]["students"][0]["score"] is None, f"{res['data']}"
        return "score=None, can_publish=False"

    check("4. GET bang diem project_sv005 chua cham", t4)

    # 5. Quản lý công bố khi chưa đủ điểm -> 409 INCOMPLETE_SCORES
    def t5():
        st, res = http_request(
            "POST", f"/results/registrations/{ids['project_sv005_id']}/publish", token=tokens["admin"]
        )
        assert st == 409 and res.get("error_code") == "INCOMPLETE_SCORES", f"{st} {res}"
        return "409 INCOMPLETE_SCORES"

    check("5. POST publish khi chua cham du -> INCOMPLETE_SCORES", t5)

    # 6. GV002 chỉnh ngưỡng đạt Đồ án lên 5.00 -> OK
    def t6():
        st, res = http_request(
            "PATCH",
            f"/results/registrations/{ids['project_sv005_id']}/threshold",
            token=tokens["gv02"],
            body={"pass_threshold": 5.0},
        )
        assert st == 200 and Decimal(str(res["data"]["pass_threshold"])) == Decimal("5.00"), f"{st} {res}"
        return "pass_threshold=5.00"

    check("6. PATCH threshold Do an -> 5.00", t6)

    # 7. GV001 chỉnh ngưỡng đạt trên hồ sơ Tiểu luận -> 400 NOT_PROJECT_REGISTRATION
    def t7():
        st, res = http_request(
            "PATCH",
            f"/results/registrations/{ids['essay_group1_id']}/threshold",
            token=tokens["gv01"],
            body={"pass_threshold": 5.0},
        )
        assert st == 400 and res.get("error_code") == "NOT_PROJECT_REGISTRATION", f"{st} {res}"
        return "400 NOT_PROJECT_REGISTRATION"

    check("7. PATCH threshold Tieu luan -> NOT_PROJECT_REGISTRATION", t7)

    # 8. GV001 chấm chung (SHARED) cho Nhóm 1 -> cả 3 SV nhận 9.00
    def t8():
        st, res = http_request(
            "PUT",
            f"/results/registrations/{ids['essay_group1_id']}/scores",
            token=tokens["gv01"],
            body={"shared_score": 9.0},
        )
        assert st == 200 and len(res["data"]["students"]) == 3, f"{st} {res}"
        assert all(Decimal(str(s["score"])) == Decimal("9.00") for s in res["data"]["students"]), f"{res['data']}"
        return "3 SV cung nhan 9.00"

    check("8. PUT scores SHARED cho Nhom 1 -> ca 3 SV nhan 9.00", t8)

    # 9. GV002 chấm điểm SV005 = 4.50 (< ngưỡng 5.00 -> is_passed=False)
    def t9():
        st, res = http_request(
            "PUT",
            f"/results/registrations/{ids['project_sv005_id']}/scores",
            token=tokens["gv02"],
            body={"shared_score": 4.5},
        )
        assert st == 200 and res["data"]["can_publish"] is True, f"{st} {res}"
        assert res["data"]["students"][0]["is_passed"] is False, f"{res['data']}"
        return "score=4.50 < 5.00 -> is_passed=False"

    check("9. PUT scores project_sv005 = 4.50 -> is_passed=False", t9)

    # 10. Quản lý xem danh sách chờ công bố -> thấy essay_group1 và project_sv005
    def t10():
        st, res = http_request("GET", "/results/pending-publication", token=tokens["admin"])
        assert st == 200, f"{st} {res}"
        reg_ids = {item["registration_id"] for item in res["data"]}
        assert ids["essay_group1_id"] in reg_ids and ids["project_sv005_id"] in reg_ids, f"{reg_ids}"
        return f"pending_ids={sorted(reg_ids)}"

    check("10. GET pending-publication -> thay Nhom 1 & SV005", t10)

    # 11. SV005 xem điểm của mình TRƯỚC khi công bố -> []
    def t11():
        st, res = http_request("GET", "/results/me", token=tokens["sv05"])
        assert st == 200 and res["data"] == [], f"{st} {res}"
        return "[] (chua cong bo)"

    check("11. GET /results/me (sv05 truoc cong bo) -> rong", t11)

    # 12. Quản lý công bố điểm project_sv005 -> OK
    def t12():
        st, res = http_request(
            "POST", f"/results/registrations/{ids['project_sv005_id']}/publish", token=tokens["admin"]
        )
        assert st == 200 and res["data"]["is_published"] is True, f"{st} {res}"
        return "is_published=True"

    check("12. POST publish project_sv005 -> OK", t12)

    # 13. SV005 xem điểm SAU khi công bố -> thấy 4.50, is_passed=False
    def t13():
        st, res = http_request("GET", "/results/me", token=tokens["sv05"])
        assert st == 200 and len(res["data"]) == 1, f"{st} {res}"
        item = res["data"][0]
        assert Decimal(str(item["score"])) == Decimal("4.50") and item["is_passed"] is False, f"{item}"
        return "score=4.50, is_passed=False"

    check("13. GET /results/me (sv05 sau cong bo) -> thay diem", t13)

    # 14. GV002 cố sửa điểm sau khi đã công bố -> 409 SCORE_ALREADY_PUBLISHED
    def t14():
        st, res = http_request(
            "PUT",
            f"/results/registrations/{ids['project_sv005_id']}/scores",
            token=tokens["gv02"],
            body={"shared_score": 8.0},
        )
        assert st == 409 and res.get("error_code") == "SCORE_ALREADY_PUBLISHED", f"{st} {res}"
        return "409 SCORE_ALREADY_PUBLISHED"

    check("14. PUT scores sau khi cong bo -> SCORE_ALREADY_PUBLISHED", t14)

    # 15. GV002 cố đổi ngưỡng đạt sau khi đã công bố -> 409 SCORE_ALREADY_PUBLISHED
    def t15():
        st, res = http_request(
            "PATCH",
            f"/results/registrations/{ids['project_sv005_id']}/threshold",
            token=tokens["gv02"],
            body={"pass_threshold": 4.0},
        )
        assert st == 409 and res.get("error_code") == "SCORE_ALREADY_PUBLISHED", f"{st} {res}"
        return "409 SCORE_ALREADY_PUBLISHED"

    check("15. PATCH threshold sau khi cong bo -> SCORE_ALREADY_PUBLISHED", t15)

    # 16. Quản lý xem dropdown scopes -> có sections và periods
    def t16():
        st, res = http_request("GET", "/results/scopes", token=tokens["admin"])
        assert st == 200 and len(res["data"]["sections"]) >= 2 and len(res["data"]["periods"]) >= 1, f"{st} {res}"
        return f"sections={len(res['data']['sections'])}, periods={len(res['data']['periods'])}"

    check("16. GET /results/scopes (admin)", t16)

    # 17. Quản lý xem thống kê Tiểu luận ITE401-01 -> 3 đạt, 0 trượt, 0 chưa chấm
    def t17():
        st, res = http_request(
            "GET",
            f"/results/statistics?registration_type=ESSAY&scope_id={ids['sec1_id']}",
            token=tokens["admin"],
        )
        d = res["data"]
        assert st == 200 and d["passed"] == 3 and d["failed"] == 0 and d["ungraded"] == 0, f"{st} {res}"
        return f"passed={d['passed']}, failed={d['failed']}, ungraded={d['ungraded']}, rate={d['pass_rate']}%"

    check("17. GET statistics ESSAY ITE401-01 (admin)", t17)

    # 18. Quản lý xem thống kê Đồ án DA-2026-1 -> 1 đạt (SV006), 1 trượt (SV005), 0 chưa chấm
    def t18():
        st, res = http_request(
            "GET",
            f"/results/statistics?registration_type=PROJECT&scope_id={ids['period1_id']}",
            token=tokens["admin"],
        )
        d = res["data"]
        assert st == 200 and d["passed"] == 1 and d["failed"] == 1 and d["ungraded"] == 0, f"{st} {res}"
        return f"passed={d['passed']}, failed={d['failed']}, ungraded={d['ungraded']}, rate={d['pass_rate']}%"

    check("18. GET statistics PROJECT DA-2026-1 (admin)", t18)

    # 19. GV002 xem thống kê lớp GV001 (ITE401-01) -> 403 NOT_SECTION_LECTURER
    def t19():
        st, res = http_request(
            "GET",
            f"/results/statistics?registration_type=ESSAY&scope_id={ids['sec1_id']}",
            token=tokens["gv02"],
        )
        assert st == 403 and res.get("error_code") == "NOT_SECTION_LECTURER", f"{st} {res}"
        return "403 NOT_SECTION_LECTURER"

    check("19. GET statistics lop cua GV khac -> NOT_SECTION_LECTURER", t19)

    print(f"\n=== KET QUA M6: {passed} PASS / {failed} FAIL ===\n")
    if failed > 0:
        sys.exit(1)


def main() -> None:
    proc: subprocess.Popen | None = None
    try:
        ids = asyncio.run(load_and_reset_seed_state())
        if is_server_up():
            print(f"[INFO] Phat hien server dang chay tai {BASE_URL}")
        else:
            print(f"[INFO] Chua thay server, dang tu khoi dong uvicorn tai {BASE_URL}...")
            proc = start_temp_server()
            print("[INFO] Server da san sang!")

        run_all_tests(ids)
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            print("[INFO] Da tat server tam thoi.")
        try:
            asyncio.run(load_and_reset_seed_state())
            print("[INFO] Da khoi phuc du lieu mau M6 ve trang thai ban dau.")
        except Exception as exc:
            print(f"[WARN] Khong the khoi phuc du lieu M6: {exc}")


if __name__ == "__main__":
    main()
