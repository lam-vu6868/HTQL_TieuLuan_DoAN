"""Kịch bản test tự động cho M5 BE (Quản lý mốc nộp Đồ án tốt nghiệp).

Cách chạy (từ thư mục WEB/BE, đã bật venv):
    python tests/test_milestone_flow.py

Tính năng:
- Tự phát hiện server tại https://localhost:8000; nếu chưa bật sẽ tự khởi động uvicorn tạm thời.
- Tự dọn sạch mọi mốc test (`sequence_no >= 4`) trước & sau khi chạy để DB luôn sạch.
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
from datetime import datetime, timedelta, timezone
from pathlib import Path

BE_DIR = Path(__file__).resolve().parents[1]
if str(BE_DIR) not in sys.path:
    sys.path.insert(0, str(BE_DIR))

from app.core.asyncio_compat import apply_windows_selector_loop

apply_windows_selector_loop()

from sqlalchemy import delete, select  # noqa: E402

from app.core.database import AsyncSessionLocal, engine  # noqa: E402
from app.models.account import Student  # noqa: E402
from app.models.registration import SupervisorAssignment  # noqa: E402
from app.models.submission import Milestone  # noqa: E402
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


async def load_and_clean_seed_state() -> dict[str, int]:
    """Lấy ID phân công mẫu (SV005/GV002 và SV006/GV001) và dọn mốc test (sequence_no >= 4)."""
    async with AsyncSessionLocal() as db:
        sv05 = await db.scalar(select(Student).where(Student.student_code == "SV005"))
        sv06 = await db.scalar(select(Student).where(Student.student_code == "SV006"))
        if not sv05 or not sv06:
            raise RuntimeError("Thiếu dữ liệu seed (SV005 / SV006). Hãy chạy `python seed.py` trước.")

        asg_sv05 = await db.scalar(
            select(SupervisorAssignment).where(SupervisorAssignment.student_id == sv05.id)
        )
        asg_sv06 = await db.scalar(
            select(SupervisorAssignment).where(SupervisorAssignment.student_id == sv06.id)
        )
        if not asg_sv05 or not asg_sv06:
            raise RuntimeError("Thiếu phân công mẫu cho SV005 / SV006.")

        await db.execute(
            delete(Milestone).where(
                Milestone.assignment_id.in_([asg_sv05.id, asg_sv06.id]),
                Milestone.sequence_no >= 4,
            )
        )
        ms1_sv05 = await db.scalar(
            select(Milestone).where(
                Milestone.assignment_id == asg_sv05.id,
                Milestone.sequence_no == 1,
            )
        )
        if not ms1_sv05:
            raise RuntimeError("Thiếu mốc 1 của SV005.")

        await db.commit()
        ids = {
            "asg_sv05_id": asg_sv05.id,
            "asg_sv06_id": asg_sv06.id,
            "ms1_sv05_id": ms1_sv05.id,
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
    ctx: dict[str, int] = {}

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
        "gv01": login("gv01@bdu.edu.vn"),
        "gv02": login("gv02@bdu.edu.vn"),
        "sv05": login("sv05@student.bdu.edu.vn"),
    }
    future_deadline = (datetime.now(timezone.utc) + timedelta(days=45)).isoformat()

    print("\n=== BAT DAU TEST M5 (MOC NOP DO AN) ===")

    # 1. SV005 xem danh sách mốc của mình -> thấy 3 mốc, mốc 1 đã nộp trễ
    def t1():
        st, res = http_request("GET", "/milestones", token=tokens["sv05"])
        assert st == 200 and len(res["data"]) == 3, f"{st} {res}"
        ms1 = res["data"][0]
        assert ms1["sequence_no"] == 1 and ms1["has_submission"] is True and ms1["is_late"] is True, f"{ms1}"
        return "3 moc, moc 1 has_submission=True, is_late=True"

    check("1. GET /milestones (sv05 xem moc cua minh)", t1)

    # 2. SV005 xem trộm mốc của SV006 -> 403 NOT_OWNER
    def t2():
        st, res = http_request(
            "GET", f"/milestones?assignment_id={ids['asg_sv06_id']}", token=tokens["sv05"]
        )
        assert st == 403 and res.get("error_code") == "NOT_OWNER", f"{st} {res}"
        return "403 NOT_OWNER"

    check("2. GET /milestones phan cong SV khac -> NOT_OWNER", t2)

    # 3. GV002 xem mốc của phân công thuộc GV001 -> 403 NOT_SUPERVISOR
    def t3():
        st, res = http_request(
            "GET", f"/milestones?assignment_id={ids['asg_sv06_id']}", token=tokens["gv02"]
        )
        assert st == 403 and res.get("error_code") == "NOT_SUPERVISOR", f"{st} {res}"
        return "403 NOT_SUPERVISOR"

    check("3. GET /milestones phan cong GV khac -> NOT_SUPERVISOR", t3)

    # 4. GV001 cố tạo mốc trên phân công của GV002 -> 403 NOT_SUPERVISOR
    def t4():
        st, res = http_request(
            "POST",
            "/milestones",
            token=tokens["gv01"],
            body={
                "assignment_id": ids["asg_sv05_id"],
                "milestone_name": "Mốc trái phép",
                "sequence_no": 4,
                "deadline": future_deadline,
                "is_final": False,
            },
        )
        assert st == 403 and res.get("error_code") == "NOT_SUPERVISOR", f"{st} {res}"
        return "403 NOT_SUPERVISOR"

    check("4. POST /milestones sai GVHD -> NOT_SUPERVISOR", t4)

    # 5. GV002 tạo mốc trùng sequence_no=1 -> 409 MILESTONE_SEQUENCE_DUPLICATE
    def t5():
        st, res = http_request(
            "POST",
            "/milestones",
            token=tokens["gv02"],
            body={
                "assignment_id": ids["asg_sv05_id"],
                "milestone_name": "Trùng thứ tự",
                "sequence_no": 1,
                "deadline": future_deadline,
                "is_final": False,
            },
        )
        assert st == 409 and res.get("error_code") == "MILESTONE_SEQUENCE_DUPLICATE", f"{st} {res}"
        return "409 MILESTONE_SEQUENCE_DUPLICATE"

    check("5. POST /milestones trung sequence_no -> MILESTONE_SEQUENCE_DUPLICATE", t5)

    # 6. GV002 tạo thêm mốc cuối thứ 2 -> 409 FINAL_MILESTONE_DUPLICATE
    def t6():
        st, res = http_request(
            "POST",
            "/milestones",
            token=tokens["gv02"],
            body={
                "assignment_id": ids["asg_sv05_id"],
                "milestone_name": "Mốc cuối thứ 2",
                "sequence_no": 4,
                "deadline": future_deadline,
                "is_final": True,
            },
        )
        assert st == 409 and res.get("error_code") == "FINAL_MILESTONE_DUPLICATE", f"{st} {res}"
        return "409 FINAL_MILESTONE_DUPLICATE"

    check("6. POST /milestones trung moc cuoi -> FINAL_MILESTONE_DUPLICATE", t6)

    # 7. GV002 tạo mốc mới hợp lệ (sequence_no=4, is_final=False) -> OK
    def t7():
        st, res = http_request(
            "POST",
            "/milestones",
            token=tokens["gv02"],
            body={
                "assignment_id": ids["asg_sv05_id"],
                "milestone_name": "Bổ sung demo trước bảo vệ",
                "sequence_no": 4,
                "deadline": future_deadline,
                "is_final": False,
            },
        )
        assert st == 200 and res["data"]["sequence_no"] == 4, f"{st} {res}"
        ctx["new_ms_id"] = res["data"]["id"]
        return f"created id={ctx['new_ms_id']}"

    check("7. POST /milestones tao moc moi hop le -> OK", t7)

    # 8. GV002 cập nhật tên mốc mới -> OK
    def t8():
        st, res = http_request(
            "PUT",
            f"/milestones/{ctx['new_ms_id']}",
            token=tokens["gv02"],
            body={"milestone_name": "Demo sản phẩm hoàn chỉnh"},
        )
        assert st == 200 and res["data"]["milestone_name"] == "Demo sản phẩm hoàn chỉnh", f"{st} {res}"
        return "updated milestone_name"

    check("8. PUT /milestones/{id} cap nhat ten moc -> OK", t8)

    # 9. GV002 đổi mốc 4 thành is_final=True khi mốc 3 đang là cuối -> 409 FINAL_MILESTONE_DUPLICATE
    def t9():
        st, res = http_request(
            "PUT",
            f"/milestones/{ctx['new_ms_id']}",
            token=tokens["gv02"],
            body={"is_final": True},
        )
        assert st == 409 and res.get("error_code") == "FINAL_MILESTONE_DUPLICATE", f"{st} {res}"
        return "409 FINAL_MILESTONE_DUPLICATE"

    check("9. PUT /milestones/{id} is_final=True trung moc cuoi -> FINAL_MILESTONE_DUPLICATE", t9)

    # 10. GV002 xóa mốc 1 đã có bài nộp -> 409 MILESTONE_HAS_SUBMISSIONS
    def t10():
        st, res = http_request(
            "DELETE", f"/milestones/{ids['ms1_sv05_id']}", token=tokens["gv02"]
        )
        assert st == 409 and res.get("error_code") == "MILESTONE_HAS_SUBMISSIONS", f"{st} {res}"
        return "409 MILESTONE_HAS_SUBMISSIONS"

    check("10. DELETE moc da co bai nop -> MILESTONE_HAS_SUBMISSIONS", t10)

    # 11. GV002 xóa mốc 4 mới tạo (chưa có bài nộp) -> OK
    def t11():
        st, res = http_request(
            "DELETE", f"/milestones/{ctx['new_ms_id']}", token=tokens["gv02"]
        )
        assert st == 200 and res["success"] is True, f"{st} {res}"
        return "deleted"

    check("11. DELETE moc chua co bai nop -> OK", t11)

    print(f"\n=== KET QUA M5: {passed} PASS / {failed} FAIL ===\n")
    if failed > 0:
        sys.exit(1)


def main() -> None:
    proc: subprocess.Popen | None = None
    try:
        ids = asyncio.run(load_and_clean_seed_state())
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
            asyncio.run(load_and_clean_seed_state())
            print("[INFO] Da don sach du lieu test M5.")
        except Exception as exc:
            print(f"[WARN] Khong the don du lieu test M5: {exc}")


if __name__ == "__main__":
    main()
