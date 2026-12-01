"""Định nghĩa các hằng số Enum dùng chung cho DB model và nghiệp vụ toàn hệ thống.

Gồm 5 Enum:
- Role: vai trò tài khoản (MANAGER, LECTURER, STUDENT).
- GradingMode: chế độ chấm Tiểu luận (SHARED = chấm chung nhóm, INDIVIDUAL = chấm riêng từng SV).
- RegistrationType: loại hồ sơ (ESSAY = Tiểu luận, PROJECT = Đồ án tốt nghiệp).
- Status: trạng thái duyệt hồ sơ (DRAFT -> PENDING -> APPROVED / REJECTED).
- PublishStatus: trạng thái công bố điểm (UNPUBLISHED, PUBLISHED).
"""

from enum import Enum


class Role(str, Enum):
    MANAGER = "MANAGER"
    LECTURER = "LECTURER"
    STUDENT = "STUDENT"


class GradingMode(str, Enum):
    SHARED = "SHARED"          # chấm chung: cả nhóm cùng một điểm
    INDIVIDUAL = "INDIVIDUAL"  # chấm riêng: mỗi sinh viên một điểm


class RegistrationType(str, Enum):
    ESSAY = "ESSAY"      # Tiểu luận
    PROJECT = "PROJECT"  # Đồ án


class Status(str, Enum):
    DRAFT = "DRAFT"
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class PublishStatus(str, Enum):
    UNPUBLISHED = "UNPUBLISHED"
    PUBLISHED = "PUBLISHED"