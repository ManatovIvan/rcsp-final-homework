from tests.conftest import auth


async def test_user_cannot_open_admin_endpoints(client, user_token):
    response = await client.get("/admin/users", headers=auth(user_token))
    assert response.status_code == 403

    response = await client.put(
        "/admin/users/1/role", json={"role": "ADMIN"}, headers=auth(user_token)
    )
    assert response.status_code == 403


async def test_admin_lists_users_and_changes_role(client, admin_token, user_token):
    response = await client.get("/admin/users", headers=auth(admin_token))
    assert response.status_code == 200
    users = response.json()
    assert any(u["email"] == "user@example.com" for u in users)

    target = next(u for u in users if u["email"] == "user@example.com")
    response = await client.put(
        f"/admin/users/{target['id']}/role", json={"role": "ADMIN"}, headers=auth(admin_token)
    )
    assert response.status_code == 200
    assert response.json()["role"] == "ADMIN"

    response = await client.get("/admin/users", headers=auth(user_token))
    assert response.status_code == 200


async def test_admin_change_role_unknown_user(client, admin_token):
    response = await client.put(
        "/admin/users/9999/role", json={"role": "ADMIN"}, headers=auth(admin_token)
    )
    assert response.status_code == 404
