import pytest


@pytest.fixture
def project_id(client):
    return client.post("/api/projects", json={"name": "课题"}).json()["id"]


def test_create_literature(client, project_id):
    res = client.post("/api/literature", json={
        "project_id": project_id,
        "title": "Metformin activates AMPK",
        "authors": "Zhang Y, Li X",
        "journal": "Nature Medicine",
        "year": 2023,
        "doi": "10.1038/nm.test"
    })
    assert res.status_code == 201
    data = res.json()
    assert data["title"] == "Metformin activates AMPK"
    assert data["wiki_status"] == "pending"


def test_list_literature_by_project(client, project_id):
    client.post("/api/literature", json={"project_id": project_id, "title": "Paper A"})
    client.post("/api/literature", json={"project_id": project_id, "title": "Paper B"})
    res = client.get(f"/api/literature?project_id={project_id}")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_duplicate_doi_rejected(client, project_id):
    payload = {"project_id": project_id, "title": "A", "doi": "10.1234/dup"}
    client.post("/api/literature", json=payload)
    res = client.post("/api/literature", json={**payload, "title": "B"})
    assert res.status_code == 409


def test_update_wiki_status(client, project_id):
    lid = client.post("/api/literature", json={
        "project_id": project_id, "title": "Test"
    }).json()["id"]
    res = client.patch(f"/api/literature/{lid}", json={"wiki_status": "done"})
    assert res.status_code == 200
    assert res.json()["wiki_status"] == "done"


def test_delete_literature(client, project_id):
    lid = client.post("/api/literature", json={
        "project_id": project_id, "title": "Del"
    }).json()["id"]
    assert client.delete(f"/api/literature/{lid}").status_code == 204
    assert client.get(f"/api/literature/{lid}").status_code == 404


def test_full_text_search(client, project_id):
    client.post("/api/literature", json={
        "project_id": project_id, "title": "AMPK pathway study",
        "abstract": "Metformin activates AMPK in liver cells"
    })
    client.post("/api/literature", json={
        "project_id": project_id, "title": "Insulin resistance review",
        "abstract": "Overview of glucose metabolism"
    })
    res = client.get(f"/api/literature/search?q=AMPK&project_id={project_id}")
    assert res.status_code == 200
    results = res.json()
    assert len(results) == 1
    assert "AMPK" in results[0]["title"]
