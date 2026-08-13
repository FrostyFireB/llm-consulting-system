from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_password_does_not_store_plain_password():
    password = "strong-password-123"

    password_hash = hash_password(password)

    assert password_hash != password
    assert verify_password(password, password_hash)


def test_verify_password_rejects_wrong_password():
    password_hash = hash_password("correct-password")

    assert not verify_password("wrong-password", password_hash)


def test_create_and_decode_access_token():
    token = create_access_token(user_id=123, role="user")

    payload = decode_token(token)

    assert payload["sub"] == "123"
    assert payload["role"] == "user"
    assert "iat" in payload
    assert "exp" in payload