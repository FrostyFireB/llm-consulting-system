from app.infra.redis import token_key


def test_token_key_contains_client_id():
    assert token_key("abc-123") == "client:abc-123:jwt"