from datetime import UTC, datetime, timedelta

import pytest
from jose import jwt

from app.core.config import settings
from app.core.jwt import WebTokenError, decode_token


def test_decode_valid_token():
    token = jwt.encode(
        {
            "sub": "123",
            "role": "user",
            "iat": int(datetime.now(UTC).timestamp()),
            "exp": int((datetime.now(UTC) + timedelta(minutes=10)).timestamp()),
        },
        settings.jwt_secret,
        algorithm=settings.jwt_alg,
    )

    payload = decode_token(token)

    assert payload["sub"] == "123"
    assert payload["role"] == "user"


def test_decode_invalid_token_rejected():
    with pytest.raises(WebTokenError):
        decode_token("not-a-valid-token")