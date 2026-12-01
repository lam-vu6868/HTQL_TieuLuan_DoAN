"""Kịch bản test tự động cho M4 BE (Đăng ký Đồ án tốt nghiệp, duyệt đề tài & phân công GVHD).

Cách chạy (từ thư mục WEB/BE, đã bật venv):
    python tests/test_project_flow.py

Tính năng:
- Tự phát hiện server tại https://localhost:8000; nếu chưa bật sẽ tự khởi động uvicorn tạm thời.
- Tự dọn sạch hồ sơ & phân công test của SV003 trước & sau khi chạy để DB luôn sạch.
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

BE_DIR = Path(__file__).resolve().parents[1]
if str(BE_DIR) not in sys.path:
    sys.path.insert(0, str(BE_DIR))

from app.core.asyncio_compat import apply_windows_selector_loop

apply_windows_selector_loop()

from sqlalchemy import delete, select  # noqa: E402

from app.core.database import AsyncSessionLocal, engine  # noqa: E402
from app.models.account import Student  # noqa: E402
from app.models.enums import RegistrationType  # noqa: E402
from app.models.registration import SupervisorAssignment, TopicRegistration  # noqa: E402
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


async def cleanup_sv003_project_data() -> None:
    """Dọn hồ sơ Đồ án & phân công GVHD test của SV003 để test lặp lại sạch sẽ."""
    async with AsyncSessionLocal() as db:
        sv03 = await db.scalar(select(Student).where(Student.student_code == "SV003"))
        if not sv03:
            raise RuntimeError("Thiếu dữ liệu seed SV003. Hãy chạy `python seed.py` trước.")
        await db.execute(
            delete(TopicRegistration).where(
                TopicRegistration.registration_type == RegistrationType.PROJECT,
                TopicRegistration.submitter_id == sv03.id,
            )
        )
        await db.execute(
            delete(SupervisorAssignment).where(SupervisorAssignment.student_id == sv03.id)
        )
        await db.commit()
    await engine.dispose()


def login(email: str, password: str = seed_data.DEFAULT_PASSWORD) -> str:
    status, res = http_request("POST", "/auth/login", body={"email": email, "password": password})
    assert status == 200 and res.get("success") is True, f"Login thất bại cho {email}: {status} {res}"
    return res["data"]["access_token"]


def run_all_tests() -> None:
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
        "sv03": login("sv03@student.bdu.edu.vn"),
        "sv04": login("sv04@student.bdu.edu.vn"),
        "sv05": login("sv05@student.bdu.edu.vn"),
    }

    print("\n=== BAT DAU TEST M4 (DANG KY DO AN & PHAN CONG GVHD) ===")

    # 1. Xem danh sách đợt Đồ án
    def t1():
        st, res = http_request("GET", "/project/periods", token=tokens["sv03"])
        assert st == 200 and len(res["data"]) >= 1, f"{st} {res}"
        period = next((p for p in res["data"] if p["period_code"] == "DA-2026-1"), None)
        assert period is not None and period["is_registration_open"] is True, f"{period}"
        ctx["period_id"] = period["id"]
        return f"DA-2026-1 id={period['id']}, open=True"

    check("1. GET /project/periods (DA-2026-1 dang mo)", t1)

    # 2. Xem danh sách giảng viên
    def t2():
        st, res = http_request("GET", "/project/lecturers", token=tokens["sv03"])
        assert st == 200 and len(res["data"]) >= 2, f"{st} {res}"
        gv1 = next((l for l in res["data"] if l["lecturer_code"] == "GV001"), None)
        gv2 = next((l for l in res["data"] if l["lecturer_code"] == "GV002"), None)
        assert gv1 and gv2, f"{res['data']}"
        ctx["gv1_id"] = gv1["id"]
        ctx["gv2_id"] = gv2["id"]
        return f"GV001={gv1['id']}, GV002={gv2['id']}"

    check("2. GET /project/lecturers", t2)

    # 3. SV005 (đã có GVHD) gửi đề xuất -> 409 SUPERVISOR_ALREADY_ASSIGNED
    def t3():
        st, res = http_request(
            "POST",
            "/project/registrations",
            token=tokens["sv05"],
            body={
                "period_id": ctx["period_id"],
                "proposed_lecturer_id": ctx["gv1_id"],
                "topic_title": "Đề tài trùng",
                "description": "SV005 đã có GVHD rồi",
            },
        )
        assert st == 409 and res.get("error_code") == "SUPERVISOR_ALREADY_ASSIGNED", f"{st} {res}"
        return "409 SUPERVISOR_ALREADY_ASSIGNED"

    check("3. POST /project/registrations khi da co GVHD -> SUPERVISOR_ALREADY_ASSIGNED", t3)

    # 4. SV004 (đang có hồ sơ PENDING) gửi thêm -> 409 ALREADY_REGISTERED
    def t4():
        st, res = http_request(
            "POST",
            "/project/registrations",
            token=tokens["sv04"],
            body={
                "period_id": ctx["period_id"],
                "proposed_lecturer_id": ctx["gv2_id"],
                "topic_title": "Đề tài gửi trùng",
                "description": "SV004 đang có hồ sơ PENDING",
            },
        )
        assert st == 409 and res.get("error_code") == "ALREADY_REGISTERED", f"{st} {res}"
        return "409 ALREADY_REGISTERED"

    check("4. POST /project/registrations khi dang co PENDING -> ALREADY_REGISTERED", t4)

    # 5. SV003 gửi đề xuất mới cho GV001 -> OK
    def t5():
        st, res = http_request(
            "POST",
            "/project/registrations",
            token=tokens["sv03"],
            body={
                "period_id": ctx["period_id"],
                "proposed_lecturer_id": ctx["gv1_id"],
                "topic_title": "Hệ thống gợi ý khóa học bằng AI",
                "description": "Ứng dụng Collaborative Filtering và FastAPI.",
            },
        )
        assert st == 200 and res["data"]["status"] == "PENDING", f"{st} {res}"
        ctx["sv03_reg_id"] = res["data"]["id"]
        return f"reg_id={ctx['sv03_reg_id']}"

    check("5. POST /project/registrations (sv03 gui cho GV001) -> PENDING", t5)

    # 6. GV001 xem danh sách hồ sơ Đồ án PENDING -> thấy SV003
    def t6():
        st, res = http_request("GET", "/project/registrations?status=PENDING", token=tokens["gv01"])
        assert st == 200, f"{st} {res}"
        found = next((r for r in res["data"] if r["id"] == ctx["sv03_reg_id"]), None)
        assert found is not None and found["submitter"]["student_code"] == "SV003", f"{res['data']}"
        return "thay ho so SV003"

    check("6. GET /project/registrations (gv01 thay SV003)", t6)

    # 7. GV002 (không phải GV được đề xuất) duyệt hồ sơ SV003 -> 403 NOT_PROPOSED_LECTURER
    def t7():
        st, res = http_request(
            "POST",
            f"/project/registrations/{ctx['sv03_reg_id']}/review",
            token=tokens["gv02"],
            body={"decision": "APPROVED"},
        )
        assert st == 403 and res.get("error_code") == "NOT_PROPOSED_LECTURER", f"{st} {res}"
        return "403 NOT_PROPOSED_LECTURER"

    check("7. POST review sai GV de xuat -> NOT_PROPOSED_LECTURER", t7)

    # 8. GV001 từ chối hồ sơ SV003 kèm lý do -> REJECTED
    def t8():
        st, res = http_request(
            "POST",
            f"/project/registrations/{ctx['sv03_reg_id']}/review",
            token=tokens["gv01"],
            body={"decision": "REJECTED", "reason": "Thầy đã đủ chỉ tiêu, em chọn GV khác nhé"},
        )
        assert st == 200 and res["data"]["status"] == "REJECTED", f"{st} {res}"
        return "status=REJECTED"

    check("8. POST review REJECTED (gv01) -> REJECTED", t8)

    # 9. SV003 xem hồ sơ của mình -> can_resubmit=True
    def t9():
        st, res = http_request("GET", "/project/registrations", token=tokens["sv03"])
        assert st == 200, f"{st} {res}"
        reg = next((r for r in res["data"] if r["id"] == ctx["sv03_reg_id"]), None)
        assert reg is not None and reg["can_resubmit"] is True, f"{reg}"
        return "can_resubmit=True"

    check("9. GET /project/registrations (sv03) -> can_resubmit=True", t9)

    # 10. SV003 sửa và gửi lại, đồng thời đổi sang GV002 -> PENDING, submit_count=2
    def t10():
        st, res = http_request(
            "PUT",
            f"/project/registrations/{ctx['sv03_reg_id']}",
            token=tokens["sv03"],
            body={
                "topic_title": "Hệ thống gợi ý khóa học trực tuyến",
                "description": "Đổi sang hướng đề xuất nội dung kết hợp React + FastAPI.",
                "proposed_lecturer_id": ctx["gv2_id"],
            },
        )
        assert st == 200 and res["data"]["status"] == "PENDING", f"{st} {res}"
        assert res["data"]["submit_count"] == 2 and res["data"]["proposed_lecturer_id"] == ctx["gv2_id"], f"{res['data']}"
        return "doi sang GV002, submit_count=2"

    check("10. PUT /project/registrations/{id} doi sang GV002 & gui lai -> PENDING", t10)

    # 11. GV002 duyệt hồ sơ SV003 -> APPROVED + tự tạo assignment_id
    def t11():
        st, res = http_request(
            "POST",
            f"/project/registrations/{ctx['sv03_reg_id']}/review",
            token=tokens["gv02"],
            body={"decision": "APPROVED"},
        )
        assert st == 200 and res["data"]["status"] == "APPROVED", f"{st} {res}"
        assert res["data"]["assignment_id"] is not None, f"Thiếu assignment_id: {res['data']}"
        ctx["new_asg_id"] = res["data"]["assignment_id"]
        return f"APPROVED, assignment_id={ctx['new_asg_id']}"

    check("11. POST review APPROVED (gv02) -> tu tao SupervisorAssignment", t11)

    # 12. SV003 xem phân công GVHD -> thấy phân công mới với GV002
    def t12():
        st, res = http_request("GET", "/project/assignments", token=tokens["sv03"])
        assert st == 200, f"{st} {res}"
        asg = next((a for a in res["data"] if a["id"] == ctx["new_asg_id"]), None)
        assert asg is not None and asg["lecturer_code"] == "GV002", f"{res['data']}"
        assert asg["registration_id"] == ctx["sv03_reg_id"], f"{asg}"
        return f"assignment_id={asg['id']}, GV002"

    check("12. GET /project/assignments (sv03 thay phan cong GV002)", t12)

    print(f"\n=== KET QUA M4: {passed} PASS / {failed} FAIL ===\n")
    if failed > 0:
        sys.exit(1)


def main() -> None:
    proc: subprocess.Popen | None = None
    try:
        asyncio.run(cleanup_sv003_project_data())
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
            asyncio.run(cleanup_sv003_project_data())
            print("[INFO] Da don sach du lieu test M4.")
        except Exception as exc:
            print(f"[WARN] Khong the don du lieu test M4: {exc}")


if __name__ == "__main__":
    main()
