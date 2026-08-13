from typing import Any

from jose import ExpiredSignatureError, JWTError, jwt

from app.core.config import settings


class WebTokenError(Exception):
    pass


class WebTokenExpiredError(WebTokenError):
    pass


def decode_token(token: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_alg],
        )
    except ExpiredSignatureError as exc:
        raise WebTokenExpiredError("Token expired") from exc
    except JWTError as exc:
        raise WebTokenError("Invalid token") from exc

    if "sub" not in payload:
        raise WebTokenError("Token payload does not contain sub")

    return payload