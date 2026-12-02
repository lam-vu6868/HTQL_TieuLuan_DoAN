"""Bộ dữ liệu mẫu (Seed Data) dùng cho môi trường dev/test khi chạy `python seed.py`.

Tất cả tài khoản đều dùng chung mật khẩu: `Password@123`.
Gồm các dữ liệu sẵn có:
- Tài khoản: 1 Quản lý (admin@bdu.edu.vn), 4 Giảng viên (gv01..gv04), 15 Sinh viên (sv01..sv15).
  + SV013, SV014 (thuộc ITE401-01) và SV015 (thuộc ITE401-03) là sinh viên tự do (chưa có nhóm, chưa đăng ký) để test thêm thành viên vào nhóm.
- Môn học & Lớp học phần: môn ITE401 với 3 lớp (ngưỡng đạt đều là 4.00):
  + ITE401-01 (GV001, đang mở ĐK, chấm chung SHARED)
  + ITE401-02 (GV002, đã hết hạn ĐK, chấm riêng INDIVIDUAL — để test lỗi hết hạn)
  + ITE401-03 (GV003, đang mở ĐK, chấm riêng INDIVIDUAL — có đủ Đạt / Không đạt / Chưa chấm / Bị từ chối)
- Nhóm & Hồ sơ Tiểu luận: Nhóm 1 (APPROVED), Nhóm 2 (APPROVED, đã chấm riêng), Nhóm 3 (REJECTED để test sửa gửi lại),
  SV004 (PENDING), SV012 (APPROVED, chưa nộp bài & chưa chấm).
- Đợt & Hồ sơ Đồ án: đợt DA-2026-1 với SV005 & SV006 (APPROVED, có 3 mốc), SV004 & SV007 (PENDING), SV008 (REJECTED để test đổi GV gửi lại).
- Bài nộp & Điểm: có đủ đúng hạn/trễ hạn, nhận xét GV, điểm chưa công bố (Nhóm 1), điểm đã công bố Đạt (SV006, SV007, SV009) & Không đạt (SV008).
"""

from decimal import Decimal

DEFAULT_PASSWORD = "Password@123"  # chỉ dùng cho môi trường dev

ADMIN = {"email": "admin@bdu.edu.vn"}

LECTURERS = [
    {"email": "gv01@bdu.edu.vn", "lecturer_code": "GV001", "full_name": "Nguyễn Văn An"},
    {"email": "gv02@bdu.edu.vn", "lecturer_code": "GV002", "full_name": "Trần Thị Bình"},
    {"email": "gv03@bdu.edu.vn", "lecturer_code": "GV003", "full_name": "Lê Hoàng Cường"},
    {"email": "gv04@bdu.edu.vn", "lecturer_code": "GV004", "full_name": "Phạm Thị Diệu"},
]

STUDENTS = [
    {"email": "sv01@student.bdu.edu.vn", "student_code": "SV001", "full_name": "Lê Minh Châu"},
    {"email": "sv02@student.bdu.edu.vn", "student_code": "SV002", "full_name": "Phạm Quốc Dũng"},
    {"email": "sv03@student.bdu.edu.vn", "student_code": "SV003", "full_name": "Võ Thị Em"},
    {"email": "sv04@student.bdu.edu.vn", "student_code": "SV004", "full_name": "Đặng Gia Huy"},
    {"email": "sv05@student.bdu.edu.vn", "student_code": "SV005", "full_name": "Hoàng Thị Lan"},
    {"email": "sv06@student.bdu.edu.vn", "student_code": "SV006", "full_name": "Bùi Quang Minh"},
    {"email": "sv07@student.bdu.edu.vn", "student_code": "SV007", "full_name": "Nguyễn Đức Thắng"},
    {"email": "sv08@student.bdu.edu.vn", "student_code": "SV008", "full_name": "Trần Ngọc Anh"},
    {"email": "sv09@student.bdu.edu.vn", "student_code": "SV009", "full_name": "Lý Thanh Tùng"},
    {"email": "sv10@student.bdu.edu.vn", "student_code": "SV010", "full_name": "Phan Thị Mai"},
    {"email": "sv11@student.bdu.edu.vn", "student_code": "SV011", "full_name": "Đỗ Minh Khôi"},
    {"email": "sv12@student.bdu.edu.vn", "student_code": "SV012", "full_name": "Vũ Thị Hương"},
    {"email": "sv13@student.bdu.edu.vn", "student_code": "SV013", "full_name": "Ngô Minh Tuấn"},
    {"email": "sv14@student.bdu.edu.vn", "student_code": "SV014", "full_name": "Dương Thị Ngọc"},
    {"email": "sv15@student.bdu.edu.vn", "student_code": "SV015", "full_name": "Trịnh Văn Khoa"},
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
        "students": ["SV001", "SV002", "SV003", "SV004", "SV006", "SV013", "SV014"],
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
        "pass_threshold": Decimal("4.00"),
        "students": ["SV005"],
    },
    {   # Lớp chấm riêng đang mở ĐK: có đủ SV Đạt, Không đạt, Chưa chấm và hồ sơ Bị từ chối
        "section_code": "ITE401-03",
        "lecturer_code": "GV003",
        "semester": 1,
        "academic_year": "2026-2027",
        "reg_start_days": -10,
        "reg_deadline_days": 20,
        "submit_deadline_days": 35,
        "min_members": 1,
        "max_members": 3,
        "grading_mode": "INDIVIDUAL",
        "pass_threshold": Decimal("4.00"),
        "students": ["SV007", "SV008", "SV009", "SV010", "SV011", "SV012", "SV015"],
    },
]

GROUPS = [
    {
        "section_code": "ITE401-01",
        "group_name": "Nhóm 1",
        "members": ["SV001", "SV002", "SV003"],  # nhóm đủ 3 người
        "leader": "SV001",
    },
    {
        "section_code": "ITE401-03",
        "group_name": "Nhóm 2",
        "members": ["SV007", "SV008", "SV009"],  # dùng test chấm riêng từng SV (2 Đạt, 1 Không đạt)
        "leader": "SV007",
    },
    {
        "section_code": "ITE401-03",
        "group_name": "Nhóm 3",
        "members": ["SV010", "SV011"],           # hồ sơ bị từ chối để test nút Sửa & gửi lại
        "leader": "SV010",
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
    {
        "key": "essay_group2",
        "section_code": "ITE401-03",
        "group_name": "Nhóm 2",
        "submitter": "SV007",
        "status": "APPROVED",
        "topic_title": "Xây dựng REST API chuẩn hóa với FastAPI và PostgreSQL",
        "description": "Thiết kế hệ thống phân lớp Router-Service-Repository và kiểm thử tự động.",
        "submitted_days": -6,
        "reviewer": "GV003",
        "reviewed_days": -5,
    },
    {
        "key": "essay_group3",
        "section_code": "ITE401-03",
        "group_name": "Nhóm 3",
        "submitter": "SV010",
        "status": "REJECTED",
        "topic_title": "Tìm hiểu lập trình web cơ bản",
        "description": "Giới thiệu HTML và CSS.",
        "submitted_days": -3,
        "reviewer": "GV003",
        "reviewed_days": -2,
        "rejection_reason": "Đề tài quá rộng và cơ bản, nhóm cần thu hẹp phạm vi cụ thể hơn.",
    },
    {
        "key": "essay_sv012",
        "section_code": "ITE401-03",
        "group_name": None,
        "submitter": "SV012",
        "status": "APPROVED",
        "topic_title": "Tối ưu truy vấn chỉ mục trong PostgreSQL",
        "description": "So sánh B-Tree, Partial Index và Composite Index trên dữ liệu thực tế.",
        "submitted_days": -4,
        "reviewer": "GV003",
        "reviewed_days": -3,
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
    {
        "key": "project_sv007",
        "submitter": "SV007",
        "lecturer": "GV003",
        "status": "PENDING",
        "assigned": False,
        "topic_title": "Hệ thống đặt lịch khám bệnh trực tuyến",
        "description": "Quản lý lịch hẹn bác sĩ, thông báo nhắc lịch và hồ sơ bệnh nhân.",
        "submitted_days": -1,
        "reviewed_days": None,
    },
    {
        "key": "project_sv008",
        "submitter": "SV008",
        "lecturer": "GV002",
        "status": "REJECTED",
        "assigned": False,
        "topic_title": "Ứng dụng ghi chú đơn giản",
        "description": "Tạo và xóa ghi chú văn bản.",
        "submitted_days": -4,
        "reviewed_days": -3,
        "rejection_reason": "Quy mô chưa đủ cho đồ án tốt nghiệp, cần bổ sung tính năng cộng tác và đồng bộ.",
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
    {   # Tiểu luận lớp ITE401-03 nộp đúng hạn, đã có nhận xét
        "registration": "essay_group2",
        "milestone_seq": None,
        "by": "SV007",
        "filename": "tieu_luan_nhom2_fastapi.pdf",
        "submitted_days": -2,
        "is_late": False,
        "feedback": "Kiến trúc rõ ràng, kiểm thử tốt.",
        "feedback_by": "GV003",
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
    {   # Chấm chung cho nhóm 1, chưa công bố
        "registration": "essay_group1",
        "students": ["SV001", "SV002", "SV003"],
        "score": Decimal("8.50"),
        "entered_by": "GV001",
        "published": False,
    },
    {   # Chấm riêng cho nhóm 2 (ngưỡng lớp ITE401-03 = 4.00): SV007 Đạt, SV008 Không đạt, SV009 Đạt
        "registration": "essay_group2",
        "students": ["SV007"],
        "score": Decimal("8.00"),
        "entered_by": "GV003",
        "published": True,
    },
    {
        "registration": "essay_group2",
        "students": ["SV008"],
        "score": Decimal("3.50"),
        "entered_by": "GV003",
        "published": True,
    },
    {
        "registration": "essay_group2",
        "students": ["SV009"],
        "score": Decimal("6.50"),
        "entered_by": "GV003",
        "published": True,
    },
    {   # Điểm Đồ án đã công bố, để test màn hình xem điểm và thống kê
        "registration": "project_sv006",
        "students": ["SV006"],
        "score": Decimal("8.00"),
        "entered_by": "GV001",
        "published": True,
    },
]
