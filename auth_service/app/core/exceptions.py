class AppError(Exception):
    status_code = 500
    detail = "Internal server error"


class UserAlreadyExistsError(AppError):
    status_code = 409
    detail = "User already exists"


class InvalidCredentialsError(AppError):
    status_code = 401
    detail = "Invalid credentials"


class InvalidTokenError(AppError):
    status_code = 401
    detail = "Invalid token"


class TokenExpiredError(AppError):
    status_code = 401
    detail = "Token expired"


class UserNotFoundError(AppError):
    status_code = 404
    detail = "User not found"


class PermissionDeniedError(AppError):
    status_code = 403
    detail = "Permission denied"