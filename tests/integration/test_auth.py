from tests.conftest import auth


async def test_register_and_login(client):
    response = await client.post(
        "/auth/register",
        json={"email": "new@example.com", "password": "password123", "name": "New"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "USER"

    response = await client.post(
        "/auth/login", json={"email": "new@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


async def test_register_duplicate_email(client, user_token):
    response = await client.post(
        "/auth/register",
        json={"email": "user@example.com", "password": "password123", "name": "Dup"},
    )
    assert response.status_code == 409


async def test_login_wrong_password(client, user_token):
    response = await client.post(
        "/auth/login", json={"email": "user@example.com", "password": "wrong-pass"}
    )
    assert response.status_code == 401


async def test_register_short_password(client):
    response = await client.post(
        "/auth/register",
        json={"email": "short@example.com", "password": "short", "name": "Short"},
    )
    assert response.status_code == 422


async def test_profile(client, user_token):
    assert (await client.get("/auth/profile")).status_code == 401

    response = await client.get("/auth/profile", headers=auth(user_token))
    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"
