"""Kịch bản test TÍCH HỢP TOÀN DIỆN (End-to-End): Auth + M4 -> M5 (Mốc) -> M5 (Upload/Download) -> M6 (Nhận xét/Điểm/Công bố).

Kiểm tra cả các ca lỗi bảo mật/nghiệp vụ lẫn luồng chạy thành công xuyên suốt từ đầu đến cuối
trên hồ sơ Đồ án của SV003 + GV002 + Admin, sau đó tự dọn sạch DB và file upload test.

Cách chạy (từ thư mục WEB/BE, đã bật venv):
    python tests/test_submission_e2e_flow.py
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

BE_DIR = Path(__file__).resolve().parents[1]
if str(BE_DIR) not in sys.path:
    sys.path.insert(0, str(BE_DIR))

from app.core.asyncio_compat import apply_windows_selector_loop

apply_windows_selector_loop()

from sqlalchemy import delete, select  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.database import AsyncSessionLocal, engine  # noqa: E402
from app.models.account import CourseSection, Student  # noqa: E402
from app.models.enums import RegistrationType  # noqa: E402
from app.models.registration import SupervisorAssignment, TopicRegistration  # noqa: E402
from app.models.submission import Milestone, Result, Submission  # noqa: E402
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


def http_download(path: str, *, token: str | None = None) -> tuple[int, bytes]:
    """Tải file nhị phân qua HTTP GET."""
    url = f"{BASE_URL}{path}"
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=10) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def http_multipart_upload(
    path: str,
    *,
    token: str,
    fields: dict[str, str],
    filename: str,
    file_bytes: bytes,
    content_type: str = "application/pdf",
) -> tuple[int, dict]:
    """Gửi multipart/form-data upload file bằng thư viện chuẩn Python (không cần requests/httpx)."""
    boundary = f"----AntigravityBoundary{uuid4().hex}"
    chunks: list[bytes] = []

    for k, v in fields.items():
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode("utf-8"))
        chunks.append(f"{v}\r\n".encode("utf-8"))

    chunks.append(f"--{boundary}\r\n".encode("utf-8"))
    chunks.append(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode("utf-8")
    )
    chunks.append(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
    chunks.append(file_bytes)
    chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))

    payload = b"".join(chunks)
    url = f"{BASE_URL}{path}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Accept": "application/json",
    }
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=15) as resp:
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


async def cleanup_sv003_full_state() -> dict[str, int]:
    """Dọn sạch toàn bộ dữ liệu test (DB + file upload) của SV003 và trả về ID mẫu cần dùng."""
    reg_ids_to_clean: list[int] = []
    async with AsyncSessionLocal() as db:
        sv01 = await db.scalar(select(Student).where(Student.student_code == "SV001"))
        sv03 = await db.scalar(select(Student).where(Student.student_code == "SV003"))
        sec1 = await db.scalar(select(CourseSection).where(CourseSection.section_code == "ITE401-01"))
        if not sv01 or not sv03 or not sec1:
            raise RuntimeError("Thiếu dữ liệu seed. Hãy chạy `python seed.py` trước.")

        essay_group1 = await db.scalar(
            select(TopicRegistration).where(
                TopicRegistration.registration_type == RegistrationType.ESSAY,
                TopicRegistration.section_id == sec1.id,
                TopicRegistration.submitter_id == sv01.id,
            )
        )
        if not essay_group1:
            raise RuntimeError("Thiếu hồ sơ essay_group1.")

        sv03_regs = (
            await db.scalars(
                select(TopicRegistration).where(
                    TopicRegistration.registration_type == RegistrationType.PROJECT,
                    TopicRegistration.submitter_id == sv03.id,
                )
            )
        ).all()
        reg_ids_to_clean = [r.id for r in sv03_regs]

        if reg_ids_to_clean:
            await db.execute(delete(Result).where(Result.registration_id.in_(reg_ids_to_clean)))
            await db.execute(delete(Submission).where(Submission.registration_id.in_(reg_ids_to_clean)))
            await db.execute(delete(TopicRegistration).where(TopicRegistration.id.in_(reg_ids_to_clean)))

        sv03_asgs = (
            await db.scalars(
                select(SupervisorAssignment).where(SupervisorAssignment.student_id == sv03.id)
            )
        ).all()
        asg_ids = [a.id for a in sv03_asgs]
        if asg_ids:
            await db.execute(delete(Milestone).where(Milestone.assignment_id.in_(asg_ids)))
            await db.execute(delete(SupervisorAssignment).where(SupervisorAssignment.id.in_(asg_ids)))

        await db.commit()
        ids = {"essay_group1_id": essay_group1.id}
    await engine.dispose()

    # Dọn thư mục file upload test trên đĩa (nếu có)
    for rid in reg_ids_to_clean:
        folder = settings.upload_root / str(rid)
        if folder.exists():
            shutil.rmtree(folder, ignore_errors=True)
    return ids


def login(email: str, password: str = seed_data.DEFAULT_PASSWORD) -> str:
    status, res = http_request("POST", "/auth/login", body={"email": email, "password": password})
    assert status == 200 and res.get("success") is True, f"Login thất bại cho {email}: {status} {res}"
    return res["data"]["access_token"]


def run_all_tests(ids: dict[str, int]) -> None:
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

    print("\n=== BAT DAU TEST FULL E2E (AUTH + M4 -> M5 MOC -> M5 UPLOAD -> M6 DIEM) ===")

    # --- A. Bảo mật & phân quyền ---
    def t_auth_wrong_pass():
        st, _ = http_request(
            "POST", "/auth/login", body={"email": "sv03@student.bdu.edu.vn", "password": "wrong"}
        )
        assert st == 401, f"Kỳ vọng 401, nhận {st}"
        return "401 Unauthorized"

    check("A1. Login sai mat khau -> 401", t_auth_wrong_pass)

    def t_no_token():
        st, _ = http_request("GET", "/auth/me")
        assert st == 401, f"Kỳ vọng 401, nhận {st}"
        return "401 Unauthorized"

    check("A2. Goi API thieu token -> 401", t_no_token)

    tokens = {
        "admin": login("admin@bdu.edu.vn"),
        "gv02": login("gv02@bdu.edu.vn"),
        "sv01": login("sv01@student.bdu.edu.vn"),
        "sv02": login("sv02@student.bdu.edu.vn"),
        "sv03": login("sv03@student.bdu.edu.vn"),
    }

    def t_wrong_role():
        st, _ = http_request("GET", "/results/pending-publication", token=tokens["sv03"])
        assert st == 403, f"Kỳ vọng 403, nhận {st}"
        return "403 Forbidden"

    check("A3. SV goi API cua MANAGER -> 403", t_wrong_role)

    # --- B. M4: SV003 đăng ký Đồ án -> GV002 duyệt ---
    def t_m4_submit():
        _, p_res = http_request("GET", "/project/periods", token=tokens["sv03"])
        _, l_res = http_request("GET", "/project/lecturers", token=tokens["sv03"])
        period = next(p for p in p_res["data"] if p["period_code"] == "DA-2026-1")
        gv2 = next(l for l in l_res["data"] if l["lecturer_code"] == "GV002")
        st, res = http_request(
            "POST",
            "/project/registrations",
            token=tokens["sv03"],
            body={
                "period_id": period["id"],
                "proposed_lecturer_id": gv2["id"],
                "topic_title": "Hệ thống E2E kiểm thử đồ án",
                "description": "Luồng kiểm thử toàn diện M4 -> M5 -> M6.",
            },
        )
        assert st == 200 and res["data"]["status"] == "PENDING", f"{st} {res}"
        ctx["reg_id"] = res["data"]["id"]
        return f"reg_id={ctx['reg_id']}, PENDING"

    check("B1. M4 SV003 gui de xuat Do an -> PENDING", t_m4_submit)

    def t_upload_before_approved():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"])},
            filename="test.pdf",
            file_bytes=b"%PDF-1.4 test",
        )
        assert st == 409 and res.get("error_code") == "INVALID_STATUS", f"{st} {res}"
        return "409 INVALID_STATUS"

    check("B2. M5 Nop bai khi ho so chua APPROVED -> INVALID_STATUS", t_upload_before_approved)

    def t_m4_approve():
        st, res = http_request(
            "POST",
            f"/project/registrations/{ctx['reg_id']}/review",
            token=tokens["gv02"],
            body={"decision": "APPROVED"},
        )
        assert st == 200 and res["data"]["assignment_id"] is not None, f"{st} {res}"
        ctx["asg_id"] = res["data"]["assignment_id"]
        return f"APPROVED, assignment_id={ctx['asg_id']}"

    check("B3. M4 GV002 duyet Do an -> tu tao assignment_id", t_m4_approve)

    # --- C. M5 (Mốc của bạn): GV002 tạo 2 mốc (1 quá hạn, 1 đúng hạn is_final=True) ---
    def t_m5_create_milestones():
        past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        future = (datetime.now(timezone.utc) + timedelta(days=15)).isoformat()
        st1, r1 = http_request(
            "POST",
            "/milestones",
            token=tokens["gv02"],
            body={
                "assignment_id": ctx["asg_id"],
                "milestone_name": "Đề cương (đã quá hạn)",
                "sequence_no": 1,
                "deadline": past,
                "is_final": False,
            },
        )
        st2, r2 = http_request(
            "POST",
            "/milestones",
            token=tokens["gv02"],
            body={
                "assignment_id": ctx["asg_id"],
                "milestone_name": "Báo cáo cuối kỳ",
                "sequence_no": 2,
                "deadline": future,
                "is_final": True,
            },
        )
        assert st1 == 200 and st2 == 200, f"{st1} {r1} | {st2} {r2}"
        ctx["ms1_id"] = r1["data"]["id"]
        ctx["ms2_id"] = r2["data"]["id"]
        return f"ms1={ctx['ms1_id']}, ms2={ctx['ms2_id']}"

    check("C1. M5 GV002 tao 2 moc (moc 1 qua han, moc 2 cuoi ky)", t_m5_create_milestones)

    def t_m5_list_slots():
        st, res = http_request("GET", f"/submissions?registration_id={ctx['reg_id']}", token=tokens["sv03"])
        assert st == 200 and len(res["data"]) == 2, f"{st} {res}"
        assert res["data"][0]["is_overdue"] is True and res["data"][1]["is_overdue"] is False, f"{res['data']}"
        return "2 o nop, moc 1 is_overdue=True"

    check("C2. M5 (Tuan Anh) GET /submissions hien dung 2 moc vua tao", t_m5_list_slots)

    # --- D. M5 (Upload/Download của Tuấn Anh): Các ca lỗi bắt buộc ---
    def t_err_missing_milestone():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"])},
            filename="report.pdf",
            file_bytes=b"%PDF-1.4 content",
        )
        assert st == 400 and res.get("error_code") == "MILESTONE_REQUIRED", f"{st} {res}"
        return "400 MILESTONE_REQUIRED"

    check("D1. Nop Do an thieu milestone_id -> MILESTONE_REQUIRED", t_err_missing_milestone)

    def t_err_not_owner():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv01"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms2_id"])},
            filename="hack.pdf",
            file_bytes=b"%PDF-1.4 hack",
        )
        assert st == 403 and res.get("error_code") == "NOT_OWNER", f"{st} {res}"
        return "403 NOT_OWNER"

    check("D2. SV khac nop vao ho so SV003 -> NOT_OWNER", t_err_not_owner)

    def t_err_bad_ext():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms2_id"])},
            filename="virus.exe",
            file_bytes=b"MZ fake exe",
        )
        assert st == 400 and res.get("error_code") == "FILE_TYPE_NOT_ALLOWED", f"{st} {res}"
        return "400 FILE_TYPE_NOT_ALLOWED"

    check("D3. Upload file .exe sai dinh dang -> FILE_TYPE_NOT_ALLOWED", t_err_bad_ext)

    def t_err_empty_file():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms2_id"])},
            filename="empty.pdf",
            file_bytes=b"",
        )
        assert st == 400 and res.get("error_code") == "FILE_EMPTY", f"{st} {res}"
        return "400 FILE_EMPTY"

    check("D4. Upload file rong 0 bytes -> FILE_EMPTY", t_err_empty_file)

    def t_err_essay_with_milestone():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv01"],
            fields={"registration_id": str(ids["essay_group1_id"]), "milestone_id": str(ctx["ms1_id"])},
            filename="essay.pdf",
            file_bytes=b"%PDF-1.4 essay",
        )
        assert st == 400 and res.get("error_code") == "MILESTONE_NOT_ALLOWED", f"{st} {res}"
        return "400 MILESTONE_NOT_ALLOWED"

    check("D5. Nop Tieu luan kem milestone_id -> MILESTONE_NOT_ALLOWED", t_err_essay_with_milestone)

    def t_err_not_leader_submit():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv02"],
            fields={"registration_id": str(ids["essay_group1_id"])},
            filename="essay.pdf",
            file_bytes=b"%PDF-1.4 essay",
        )
        assert st == 403 and res.get("error_code") == "NOT_GROUP_LEADER", f"{st} {res}"
        return "403 NOT_GROUP_LEADER"

    check("D6. Thanh vien thuong nop bai Tieu luan nhom -> NOT_GROUP_LEADER", t_err_not_leader_submit)

    # --- E. M5 (Upload/Replace/Download thành công) ---
    def t_upload_late():
        st, res = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms1_id"])},
            filename="de_cuong_tre.pdf",
            file_bytes=b"%PDF-1.4 late submission",
        )
        assert st == 200 and res["data"]["is_late"] is True, f"{st} {res}"
        return "is_late=True"

    check("E1. SV003 nop bai vao moc 1 (qua han) -> is_late=True", t_upload_late)

    def t_upload_and_replace_ontime():
        st1, r1 = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms2_id"])},
            filename="bao_cao_v1.pdf",
            file_bytes=b"%PDF-1.4 version 1",
        )
        assert st1 == 200 and r1["data"]["is_late"] is False, f"{st1} {r1}"
        ctx["sub2_bytes"] = b"%PDF-1.4 version 2 final content"
        st2, r2 = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms2_id"])},
            filename="bao_cao_v2.pdf",
            file_bytes=ctx["sub2_bytes"],
        )
        assert st2 == 200 and r2["data"]["id"] == r1["data"]["id"], f"{st2} {r2}"
        assert r2["data"]["original_filename"] == "bao_cao_v2.pdf", f"{r2}"
        ctx["sub2_id"] = r2["data"]["id"]
        return f"sub_id={ctx['sub2_id']}, replaced -> bao_cao_v2.pdf"

    check("E2. SV003 nop dung han & thay file moi -> ghi de ban ghi", t_upload_and_replace_ontime)

    def t_download_ok_and_forbidden():
        st_ok, content = http_download(f"/submissions/{ctx['sub2_id']}/download", token=tokens["gv02"])
        assert st_ok == 200 and content == ctx["sub2_bytes"], f"status={st_ok}, len={len(content)}"
        st_deny, _ = http_download(f"/submissions/{ctx['sub2_id']}/download", token=tokens["sv01"])
        assert st_deny == 403, f"Kỳ vọng 403 cho SV001, nhận {st_deny}"
        return "GV002 download OK, SV001 -> 403"

    check("E3. Download file dung quyen (200) & sai quyen (403)", t_download_ok_and_forbidden)

    # --- F. M6 nối tiếp: Nhận xét -> Chấm điểm -> Khóa nộp file -> Công bố -> SV xem điểm ---
    def t_m6_feedback_and_verify():
        st, res = http_request(
            "PUT",
            f"/results/submissions/{ctx['sub2_id']}/feedback",
            token=tokens["gv02"],
            body={"feedback": "Báo cáo v2 trình bày mạch lạc, đủ yêu cầu!"},
        )
        assert st == 200 and "mạch lạc" in res["data"]["feedback"], f"{st} {res}"
        # Kiểm tra API GET /submissions của Tuấn Anh cũng thấy feedback này
        st2, slots = http_request("GET", f"/submissions?registration_id={ctx['reg_id']}", token=tokens["sv03"])
        assert st2 == 200 and slots["data"][1]["submission"]["feedback"] == res["data"]["feedback"]
        return "feedback dong bo ca M5 & M6"

    check("F1. M6 GV002 nhan xet bai nop & M5 hien dung feedback", t_m6_feedback_and_verify)

    def t_m6_grade_and_lock_upload():
        st, res = http_request(
            "PUT",
            f"/results/registrations/{ctx['reg_id']}/scores",
            token=tokens["gv02"],
            body={"shared_score": 8.75},
        )
        assert st == 200 and res["data"]["can_publish"] is True, f"{st} {res}"
        # Sau khi có điểm -> M5 Tuấn Anh phải khóa không cho nộp/thay file nữa!
        st_lock, r_lock = http_multipart_upload(
            "/submissions",
            token=tokens["sv03"],
            fields={"registration_id": str(ctx["reg_id"]), "milestone_id": str(ctx["ms2_id"])},
            filename="bao_cao_v3.pdf",
            file_bytes=b"%PDF-1.4 v3",
        )
        assert st_lock == 409 and r_lock.get("error_code") == "RESULT_LOCKED", f"{st_lock} {r_lock}"
        return "cham 8.75 -> nop file bi khoa 409 RESULT_LOCKED"

    check("F2. M6 cham diem 8.75 -> M5 khoa upload (RESULT_LOCKED)", t_m6_grade_and_lock_upload)

    def t_m6_publish_and_student_view():
        st_pub, r_pub = http_request(
            "POST", f"/results/registrations/{ctx['reg_id']}/publish", token=tokens["admin"]
        )
        assert st_pub == 200 and r_pub["data"]["is_published"] is True, f"{st_pub} {r_pub}"
        st_me, r_me = http_request("GET", "/results/me", token=tokens["sv03"])
        assert st_me == 200 and len(r_me["data"]) == 1, f"{st_me} {r_me}"
        assert Decimal(str(r_me["data"][0]["score"])) == Decimal("8.75") and r_me["data"][0]["is_passed"] is True
        return "published -> SV003 thay 8.75 (Dat)"

    check("F3. M6 Admin cong bo -> SV003 xem diem thay 8.75 (Dat)", t_m6_publish_and_student_view)

    print(f"\n=== KET QUA FULL E2E: {passed} PASS / {failed} FAIL ===\n")
    if failed > 0:
        sys.exit(1)


def main() -> None:
    proc: subprocess.Popen | None = None
    try:
        ids = asyncio.run(cleanup_sv003_full_state())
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
            asyncio.run(cleanup_sv003_full_state())
            print("[INFO] Da don sach du lieu DB & file upload test E2E.")
        except Exception as exc:
            print(f"[WARN] Khong the don du lieu test E2E: {exc}")


if __name__ == "__main__":
    main()
