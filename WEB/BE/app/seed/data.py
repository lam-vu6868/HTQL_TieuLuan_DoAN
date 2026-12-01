"""Bộ dữ liệu mẫu (Seed Data) dùng cho môi trường dev/test khi chạy `python seed.py`.

Tất cả tài khoản đều dùng chung mật khẩu: `Password@123`.
Gồm các dữ liệu sẵn có:
- Tài khoản: 1 Quản lý (admin@bdu.edu.vn), 2 Giảng viên (gv01, gv02), 6 Sinh viên (sv01..sv06).
- Môn học & Lớp học phần: môn ITE401 với 2 lớp — ITE401-01 (đang mở ĐK, chấm chung) và ITE401-02 (đã hết hạn ĐK, chấm riêng để test lỗi).
- Nhóm & Hồ sơ Tiểu luận: Nhóm 1 (SV001 trưởng nhóm, SV002, SV003) đã được duyệt; SV004 làm cá nhân đang chờ duyệt.
- Đợt & Hồ sơ Đồ án: đợt DA-2026-1 với SV005, SV006 đã duyệt (có phân công + 3 mốc nộp) và SV004 đang chờ duyệt.
- Bài nộp & Điểm: có sẵn bài nộp đúng hạn/trễ hạn, nhận xét GV, điểm chưa công bố (Nhóm 1) và điểm đã công bố (SV006) để test UI/API.
"""

from decimal import Decimal

DEFAULT_PASSWORD = "Password@123"  # chỉ dùng cho môi trường dev

ADMIN = {"email": "admin@bdu.edu.vn"}

LECTURERS = [
    {"email": "gv01@bdu.edu.vn", "lecturer_code": "GV001", "full_name": "Nguyễn Văn An"},
    {"email": "gv02@bdu.edu.vn", "lecturer_code": "GV002", "full_name": "Trần Thị Bình"},
]

STUDENTS = [
    {"email": "sv01@student.bdu.edu.vn", "student_code": "SV001", "full_name": "Lê Minh Châu"},
    {"email": "sv02@student.bdu.edu.vn", "student_code": "SV002", "full_name": "Phạm Quốc Dũng"},
    {"email": "sv03@student.bdu.edu.vn", "student_code": "SV003", "full_name": "Võ Thị Em"},
    {"email": "sv04@student.bdu.edu.vn", "student_code": "SV004", "full_name": "Đặng Gia Huy"},
    {"email": "sv05@student.bdu.edu.vn", "student_code": "SV005", "full_name": "Hoàng Thị Lan"},
    {"email": "sv06@student.bdu.edu.vn", "student_code": "SV006", "full_name": "Bùi Quang Minh"},
]

COURSE = {"course_code": "ITE401", "course_name": "Tiểu luận chuyên ngành CNTT"}

# Mọi mốc thời gian là số ngày lệch so với lúc chạy seed (âm = đã qua).
SECTIONS = [
    {   # Lớp chạy luồng chuẩn: đang mở đăng ký, hạn nộp còn xa, chấm chung
        "section_code": "ITE401-01",
        "lecturer_code": "GV001",
        "semester": 1,
        "academic_year": "2026-2027",
        "reg_start_days": -7,
        "reg_deadline_days": 14,
        "submit_deadline_days": 30,
        "min_members": 1,
        "max_members": 3,
        "grading_mode": "SHARED",
        "pass_threshold": Decimal("4.00"),
        "students": ["SV001", "SV002", "SV003", "SV004", "SV006"],
    },
    {   # Lớp đã hết hạn đăng ký, chấm riêng: để test lỗi "hết hạn đăng ký"
        "section_code": "ITE401-02",
        "lecturer_code": "GV002",
        "semester": 1,
        "academic_year": "2026-2027",
        "reg_start_days": -30,
        "reg_deadline_days": -2,
        "submit_deadline_days": 20,
        "min_members": 1,
        "max_members": 2,
        "grading_mode": "INDIVIDUAL",
        "pass_threshold": Decimal("5.00"),
        "students": ["SV005"],
    },
]

GROUPS = [
    {
        "section_code": "ITE401-01",
        "group_name": "Nhóm 1",
        "members": ["SV001", "SV002", "SV003"],  # nhóm đủ 3 người
        "leader": "SV001",
    },
]

# Tiểu luận. group_name = None nghĩa là đăng ký cá nhân.
ESSAY_REGISTRATIONS = [
    {
        "key": "essay_group1",
        "section_code": "ITE401-01",
        "group_name": "Nhóm 1",
        "submitter": "SV001",
        "status": "APPROVED",
        "topic_title": "Ứng dụng OOP trong hệ thống quản lý thư viện",
        "description": "Phân tích và thiết kế hệ thống quản lý thư viện theo hướng đối tượng.",
        "submitted_days": -5,
        "reviewer": "GV001",
        "reviewed_days": -4,
    },
    {
        "key": "essay_sv004",
        "section_code": "ITE401-01",
        "group_name": None,
        "submitter": "SV004",
        "status": "PENDING",
        "topic_title": "Các mẫu thiết kế Creational trong Python",
        "description": "Trình bày Factory, Builder, Singleton kèm ví dụ minh họa.",
        "submitted_days": -1,
        "reviewer": None,
        "reviewed_days": None,
    },
]

PROJECT_PERIOD = {
    "period_code": "DA-2026-1",
    "period_name": "Đợt Đồ án tốt nghiệp HK1 2026-2027",
    "semester": 1,
    "academic_year": "2026-2027",
    "reg_start_days": -10,
    "reg_deadline_days": 10,
}

# assigned=True: đã duyệt và có phân công GV (tạo supervisor_assignments + milestones)
PROJECT_REGISTRATIONS = [
    {
        "key": "project_sv005",
        "submitter": "SV005",
        "lecturer": "GV002",
        "status": "APPROVED",
        "assigned": True,
        "topic_title": "Hệ thống nhận diện biển số xe",
        "description": "Xây dựng ứng dụng nhận diện biển số xe bằng thị giác máy tính.",
        "submitted_days": -9,
        "reviewed_days": -8,
    },
    {
        "key": "project_sv006",
        "submitter": "SV006",
        "lecturer": "GV001",
        "status": "APPROVED",
        "assigned": True,
        "topic_title": "Website thương mại điện tử bán sách",
        "description": "Xây dựng website bán sách với ReactJS và FastAPI.",
        "submitted_days": -9,
        "reviewed_days": -8,
    },
    {
        "key": "project_sv004",
        "submitter": "SV004",
        "lecturer": "GV001",
        "status": "PENDING",
        "assigned": False,
        "topic_title": "Ứng dụng quản lý chi tiêu cá nhân",
        "description": "Ứng dụng di động theo dõi thu chi và thống kê theo tháng.",
        "submitted_days": -1,
        "reviewed_days": None,
    },
]

# Mốc tạo cho mọi phân công (hạn giống nhau để test gia hạn chung)
MILESTONES = [
    {"name": "Nộp đề cương", "sequence_no": 1, "deadline_days": -5, "is_final": False},
    {"name": "Báo cáo giữa kỳ", "sequence_no": 2, "deadline_days": 10, "is_final": False},
    {"name": "Báo cáo cuối kỳ", "sequence_no": 3, "deadline_days": 30, "is_final": True},
]

# milestone_seq = None -> bài Tiểu luận (milestone_id NULL)
SUBMISSIONS = [
    {   # Tiểu luận nộp đúng hạn, đã có nhận xét
        "registration": "essay_group1",
        "milestone_seq": None,
        "by": "SV001",
        "filename": "tieu_luan_nhom1.pdf",
        "submitted_days": -1,
        "is_late": False,
        "feedback": "Cần bổ sung phần tài liệu tham khảo.",
        "feedback_by": "GV001",
    },
    {   # Đồ án: nộp đề cương đúng hạn (hạn -5, nộp -7)
        "registration": "project_sv006",
        "milestone_seq": 1,
        "by": "SV006",
        "filename": "de_cuong_sv006.pdf",
        "submitted_days": -7,
        "is_late": False,
        "feedback": "Đề cương ổn, triển khai tiếp.",
        "feedback_by": "GV001",
    },
    {   # Đồ án: nộp đề cương trễ (hạn -5, nộp -3), chưa có nhận xét
        "registration": "project_sv005",
        "milestone_seq": 1,
        "by": "SV005",
        "filename": "de_cuong_sv005.pdf",
        "submitted_days": -3,
        "is_late": True,
        "feedback": None,
        "feedback_by": None,
    },
]

RESULTS = [
    {   # Chấm chung cho nhóm, chưa công bố
        "registration": "essay_group1",
        "students": ["SV001", "SV002", "SV003"],
        "score": Decimal("8.50"),
        "entered_by": "GV001",
        "published": False,
    },
    {   # Điểm đã công bố, để test màn hình xem điểm và thống kê
        "registration": "project_sv006",
        "students": ["SV006"],
        "score": Decimal("8.00"),
        "entered_by": "GV001",
        "published": True,
    },
]