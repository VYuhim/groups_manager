import enum


class RoleName(str, enum.Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"
