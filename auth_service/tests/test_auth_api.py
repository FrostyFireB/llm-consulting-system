import pytest


pytestmark = pytest.mark.asyncio


async def test_register_login_and_me(client):
    register_response = await client.post(
        "/auth/register",
        json={
            "email": "api-test@example.com",
            "password": "123456",
        },
    )

    assert register_response.status_code == 201
    user_data = register_response.json()
    assert user_data["email"] == "api-test@example.com"
    assert user_data["role"] == "user"
    assert "password_hash" not in user_data

    login_response = await client.post(
        "/auth/login",
        json={
            "email": "api-test@example.com",
            "password": "123456",
        },
    )

    assert login_response.status_code == 200
    token_data = login_response.json()
    assert token_data["token_type"] == "bearer"
    assert token_data["access_token"]

    me_response = await client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token_data['access_token']}",
        },
    )

    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["email"] == "api-test@example.com"
    assert me_data["role"] == "user"


async def test_register_same_email_returns_409(client):
    payload = {
        "email": "duplicate@example.com",
        "password": "123456",
    }

    first_response = await client.post("/auth/register", json=payload)
    second_response = await client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "User already exists"


async def test_login_with_wrong_password_returns_401(client):
    await client.post(
        "/auth/register",
        json={
            "email": "wrong-password@example.com",
            "password": "123456",
        },
    )

    login_response = await client.post(
        "/auth/login",
        json={
            "email": "wrong-password@example.com",
            "password": "bad-password",
        },
    )

    assert login_response.status_code == 401
    assert login_response.json()["detail"] == "Invalid credentials"


async def test_me_without_token_returns_401(client):
    response = await client.get("/auth/me")

    assert response.status_code == 401