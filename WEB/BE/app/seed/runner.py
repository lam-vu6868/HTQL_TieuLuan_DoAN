from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import password as PasswordService
from app.models.account import (
    Account, Course, CourseSection, Lecturer, SectionStudent, Student,
)
from app.models.enums import GradingMode, PublishStatus, RegistrationType, Role, Status
from app.models.registration import (
    EssayGroup, GroupMember, ProjectPeriod, SupervisorAssignment, TopicRegistration,
)
from app.models.submission import Milestone, Result, Submission
from app.seed import data


async def _get_or_create(db: AsyncSession, model, lookup: dict, extra: dict | None = None):
    obj = await db.scalar(select(model).filter_by(**lookup))
    if obj:
        for key, value in (extra or {}).items():
            setattr(obj, key, value)
        return obj, False
    obj = model(**lookup, **(extra or {}))
    db.add(obj)
    await db.flush()
    return obj, True


async def _account(db: AsyncSession, email: str, role: Role) -> Account:
    acc, _ = await _get_or_create(
        db, Account, {"email": email},
        {
            "password_hash": PasswordService.hash_password(data.DEFAULT_PASSWORD),
            "role": role,
        },
    )
    return acc


async def run_seed(db: AsyncSession) -> None:
    now = datetime.now(timezone.utc)

    def at(days: int | None):
        return None if days is None else now + timedelta(days=days)

    # 1. Admin
    admin_acc = await _account(db, data.ADMIN["email"], Role.MANAGER)

    # 2. Giảng viên
    lecturers: dict[str, Lecturer] = {}
    for l in data.LECTURERS:
        acc = await _account(db, l["email"], Role.LECTURER)
        lec, _ = await _get_or_create(
            db, Lecturer, {"account_id": acc.id},
            {"lecturer_code": l["lecturer_code"], "full_name": l["full_name"]},
        )
        lecturers[l["lecturer_code"]] = lec

    # 3. Sinh viên
    students: dict[str, Student] = {}
    for s in data.STUDENTS:
        acc = await _account(db, s["email"], Role.STUDENT)
        stu, _ = await _get_or_create(
            db, Student, {"account_id": acc.id},
            {"student_code": s["student_code"], "full_name": s["full_name"]},
        )
        students[s["student_code"]] = stu

    # 4. Môn + lớp + ghi danh
    course, _ = await _get_or_create(
        db, Course, {"course_code": data.COURSE["course_code"]},
        {"course_name": data.COURSE["course_name"]},
    )
    sections: dict[str, CourseSection] = {}
    for sec in data.SECTIONS:
        section, _ = await _get_or_create(
            db, CourseSection, {"section_code": sec["section_code"]},
            {
                "course_id": course.id,
                "lecturer_id": lecturers[sec["lecturer_code"]].id,
                "semester": sec["semester"],
                "academic_year": sec["academic_year"],
                "registration_start_at": at(sec["reg_start_days"]),
                "registration_deadline": at(sec["reg_deadline_days"]),
                "submission_deadline": at(sec["submit_deadline_days"]),
                "min_members": sec["min_members"],
                "max_members": sec["max_members"],
                "grading_mode": GradingMode(sec["grading_mode"]),
                "pass_threshold": sec["pass_threshold"],
            },
        )
        sections[sec["section_code"]] = section
        for code in sec["students"]:
            await _get_or_create(
                db, SectionStudent,
                {"section_id": section.id, "student_id": students[code].id},
            )

    # 5. Nhóm Tiểu luận
    groups: dict[tuple[str, str], EssayGroup] = {}
    for g in data.GROUPS:
        section = sections[g["section_code"]]
        group, _ = await _get_or_create(
            db, EssayGroup,
            {"section_id": section.id, "group_name": g["group_name"]},
        )
        groups[(g["section_code"], g["group_name"])] = group
        for code in g["members"]:
            await _get_or_create(
                db, GroupMember,
                {"group_id": group.id, "student_id": students[code].id},
                {"section_id": section.id, "is_leader": code == g["leader"]},
            )

    # 6. Hồ sơ đăng ký Tiểu luận
    regs: dict[str, TopicRegistration] = {}
    for r in data.ESSAY_REGISTRATIONS:
        section = sections[r["section_code"]]
        group = groups.get((r["section_code"], r["group_name"])) if r["group_name"] else None
        submitter = students[r["submitter"]]
        reg, _ = await _get_or_create(
            db, TopicRegistration,
            {
                "registration_type": RegistrationType.ESSAY,
                "section_id": section.id,
                "submitter_id": submitter.id,
            },
            {
                "topic_title": r["topic_title"],
                "description": r["description"],
                "status": Status(r["status"]),
                "group_id": group.id if group else None,
                "submit_count": 1,
                "submitted_at": at(r["submitted_days"]),
                "reviewer_id": lecturers[r["reviewer"]].id if r["reviewer"] else None,
                "reviewed_at": at(r["reviewed_days"]),
                "rejection_reason": r.get("rejection_reason"),
            },
        )
        regs[r["key"]] = reg

    # 7. Đợt Đồ án
    p = data.PROJECT_PERIOD
    period, _ = await _get_or_create(
        db, ProjectPeriod, {"period_code": p["period_code"]},
        {
            "period_name": p["period_name"],
            "semester": p["semester"],
            "academic_year": p["academic_year"],
            "registration_start_at": at(p["reg_start_days"]),
            "registration_deadline": at(p["reg_deadline_days"]),
        },
    )

    # 8. Hồ sơ Đồ án + phân công + mốc
    milestones: dict[tuple[str, int], Milestone] = {}
    for r in data.PROJECT_REGISTRATIONS:
        student = students[r["submitter"]]
        lecturer = lecturers[r["lecturer"]]
        assignment = None
        if r["assigned"]:
            assignment, _ = await _get_or_create(
                db, SupervisorAssignment,
                {"period_id": period.id, "student_id": student.id},
                {"lecturer_id": lecturer.id},
            )
            for m in data.MILESTONES:
                ms, _ = await _get_or_create(
                    db, Milestone,
                    {"assignment_id": assignment.id, "sequence_no": m["sequence_no"]},
                    {
                        "milestone_name": m["name"],
                        "deadline": at(m["deadline_days"]),
                        "is_final": m["is_final"],
                    },
                )
                milestones[(r["key"], m["sequence_no"])] = ms

        reg, _ = await _get_or_create(
            db, TopicRegistration,
            {
                "registration_type": RegistrationType.PROJECT,
                "period_id": period.id,
                "submitter_id": student.id,
            },
            {
                "topic_title": r["topic_title"],
                "description": r["description"],
                "status": Status(r["status"]),
                "proposed_lecturer_id": lecturer.id,
                "assignment_id": assignment.id if assignment else None,
                "submit_count": 1,
                "submitted_at": at(r["submitted_days"]),
                "reviewer_id": lecturer.id if r["reviewed_days"] is not None else None,
                "reviewed_at": at(r["reviewed_days"]),
                "rejection_reason": r.get("rejection_reason"),
            },
        )
        regs[r["key"]] = reg

    # 9. Bài nộp
    for s in data.SUBMISSIONS:
        reg = regs[s["registration"]]
        ms = milestones[(s["registration"], s["milestone_seq"])] if s["milestone_seq"] else None
        await _get_or_create(
            db, Submission,
            {"registration_id": reg.id, "milestone_id": ms.id if ms else None},
            {
                "submitted_by_id": students[s["by"]].id,
                "file_path": f"seed/{s['filename']}",
                "original_filename": s["filename"],
                "submitted_at": at(s["submitted_days"]),
                "is_late": s["is_late"],
                "feedback": s["feedback"],
                "feedback_by_id": lecturers[s["feedback_by"]].id if s["feedback_by"] else None,
                "feedback_at": at(s["submitted_days"] + 1) if s["feedback"] else None,
            },
        )

    # 10. Điểm
    for res in data.RESULTS:
        reg = regs[res["registration"]]
        for code in res["students"]:
            await _get_or_create(
                db, Result,
                {"registration_id": reg.id, "student_id": students[code].id},
                {
                    "score": res["score"],
                    "entered_by_id": lecturers[res["entered_by"]].id,
                    "publish_status": (
                        PublishStatus.PUBLISHED if res["published"] else PublishStatus.UNPUBLISHED
                    ),
                    "published_by_id": admin_acc.id if res["published"] else None,
                    "published_at": now if res["published"] else None,
                },
            )

    await db.commit()