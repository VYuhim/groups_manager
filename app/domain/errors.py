class DomainError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(DomainError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, 404)


class ConflictError(DomainError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, 409)


class ForbiddenError(DomainError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, 403)


class UnauthorizedError(DomainError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, 401)


class ValidationDomainError(DomainError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, 422)


class AuthenticationError(UnauthorizedError):
    pass


class PermissionDenied(ForbiddenError):
    pass


class UserNotFound(NotFoundError):
    def __init__(self):
        super().__init__("user_not_found", "User not found")


class GroupNotFound(NotFoundError):
    def __init__(self):
        super().__init__("group_not_found", "Group not found")


class DuplicateEmail(ConflictError):
    def __init__(self):
        super().__init__("email_taken", "User with this email already exists")


class DuplicateUsername(ConflictError):
    def __init__(self):
        super().__init__("username_taken", "User with this username already exists")


class InvalidCredentials(AuthenticationError):
    def __init__(self):
        super().__init__("invalid_credentials", "Incorrect email or password")


class OwnerRequired(DomainError):
    def __init__(self):
        super().__init__("owner_required", "Primary owner is required", 400)


class RoleConstraint(DomainError):
    def __init__(self, message: str):
        super().__init__("role_constraint", message, 400)


