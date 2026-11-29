from __future__ import annotations

from typing import Any


class AppException(Exception):
    def __init__(
        self,
        message: str,
        status_code: int = 400,
        error_code: str = "BAD_REQUEST",
        details: Any = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details
        super().__init__(message)


class NotFoundError(AppException):
    def __init__(self, message: str = "Resource not found", details: Any = None):
        super().__init__(message, 404, "NOT_FOUND", details)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Unauthenticated", details: Any = None):
        super().__init__(message, 401, "UNAUTHORIZED", details)


class ForbiddenError(AppException):
    def __init__(self, message: str = "Insufficient permissions", details: Any = None):
        super().__init__(message, 403, "FORBIDDEN", details)


class ConflictError(AppException):
    def __init__(self, message: str = "Resource conflict", details: Any = None):
        super().__init__(message, 409, "CONFLICT", details)


class ValidationAppError(AppException):
    def __init__(self, message: str = "Validation error", details: Any = None):
        super().__init__(message, 422, "VALIDATION_ERROR", details)


class ServiceUnavailableError(AppException):
    def __init__(self, message: str = "Service unavailable", details: Any = None):
        super().__init__(message, 503, "SERVICE_UNAVAILABLE", details)
