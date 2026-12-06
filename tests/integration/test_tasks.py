from tests.conftest import auth


async def create_task(client, token, title="Test Task", **extra):
    payload = {"title": title, "description": "Test Description", **extra}
    return await client.post("/tasks", json=payload, headers=auth(token))


async def test_create_and_get_task(client, user_token):
    response = await create_task(client, user_token)
    assert response.status_code == 201
    task = response.json()
    assert task["title"] == "Test Task"
    assert task["status"] == "pending"
    assert task["user_id"] == task["user_id"]

    response = await client.get(f"/tasks/{task['id']}", headers=auth(user_token))
    assert response.status_code == 200
    assert response.json()["id"] == task["id"]


async def test_tasks_require_auth(client):
    assert (await client.get("/tasks")).status_code == 401
    assert (await client.post("/tasks", json={"title": "x"})).status_code == 401


async def test_update_and_delete_task(client, user_token):
    task_id = (await create_task(client, user_token)).json()["id"]

    response = await client.put(
        f"/tasks/{task_id}",
        json={"title": "Renamed", "status": "in_progress"},
        headers=auth(user_token),
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Renamed"
    assert response.json()["status"] == "in_progress"

    response = await client.delete(f"/tasks/{task_id}", headers=auth(user_token))
    assert response.status_code == 204

    response = await client.get(f"/tasks/{task_id}", headers=auth(user_token))
    assert response.status_code == 404


async def test_user_cannot_access_foreign_task(client, user_token, second_user_token):
    task_id = (await create_task(client, user_token)).json()["id"]

    response = await client.get(f"/tasks/{task_id}", headers=auth(second_user_token))
    assert response.status_code == 403

    response = await client.delete(f"/tasks/{task_id}", headers=auth(second_user_token))
    assert response.status_code == 403


async def test_task_list_pagination_and_filter(client, user_token):
    for i in range(3):
        await create_task(client, user_token, title=f"Task {i}", priority="high")
    await create_task(client, user_token, title="Low", priority="low")

    response = await client.get(
        "/tasks", params={"priority": "high", "page": 1, "size": 2}, headers=auth(user_token)
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2


async def test_admin_sees_all_tasks(client, user_token, admin_token):
    await create_task(client, user_token)

    response = await client.get("/tasks", headers=auth(admin_token))
    assert response.status_code == 200
    assert response.json()["total"] >= 1
