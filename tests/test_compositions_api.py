"""The composition endpoints return mock data; these tests pin down their contract."""


def test_create_composition(client):
    response = client.post("/LinuxWebApp/", json={"data": "anything"})

    assert response.status_code == 200
    assert set(response.json()) == {"jobId", "workspaceId", "planOutput"}


def test_create_composition_requires_data(client):
    response = client.post("/LinuxWebApp/", json={})

    assert response.status_code == 400


def test_apply_composition(client):
    response = client.post("/LinuxWebApp/ws-1/Apply")

    assert response.status_code == 200
    assert "JobId" in response.json()


def test_get_and_delete_composition(client):
    assert client.get("/LinuxWebApp/ws-1").status_code == 200
    assert client.delete("/LinuxWebApp/ws-1").status_code == 200
