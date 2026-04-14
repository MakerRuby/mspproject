import pytest


def test_create_project(client):
    res = client.post("/api/projects", json={"name": "测试课题", "description": "描述"})
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "测试课题"
    assert data["id"] > 0


def test_list_projects_empty(client):
    res = client.get("/api/projects")
    assert res.status_code == 200
    assert res.json() == []


def test_list_projects_returns_created(client):
    client.post("/api/projects", json={"name": "课题A"})
    client.post("/api/projects", json={"name": "课题B"})
    res = client.get("/api/projects")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_get_project_not_found(client):
    res = client.get("/api/projects/999")
    assert res.status_code == 404


def test_get_project_found(client):
    create_res = client.post("/api/projects", json={"name": "课题X"})
    pid = create_res.json()["id"]
    res = client.get(f"/api/projects/{pid}")
    assert res.status_code == 200
    assert res.json()["name"] == "课题X"


def test_update_project(client):
    pid = client.post("/api/projects", json={"name": "旧名"}).json()["id"]
    res = client.patch(f"/api/projects/{pid}", json={"name": "新名"})
    assert res.status_code == 200
    assert res.json()["name"] == "新名"


def test_delete_project(client):
    pid = client.post("/api/projects", json={"name": "待删"}).json()["id"]
    res = client.delete(f"/api/projects/{pid}")
    assert res.status_code == 204
    assert client.get(f"/api/projects/{pid}").status_code == 404
