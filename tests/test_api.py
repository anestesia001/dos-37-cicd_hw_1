def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_ready(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json["database"] == "available"


def test_index(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["application"] == "cmdb-api"


def test_empty_servers(client):
    response = client.get("/api/servers")

    assert response.status_code == 200
    assert response.json == []


def test_create_server(client):
    response = client.post(
        "/api/servers",
        json={
            "hostname": "web-01",
            "ip_address": "192.168.10.10",
            "environment": "dev"
        }
    )

    assert response.status_code == 201
    assert response.json["hostname"] == "web-01"
    assert response.json["status"] == "active"


def test_invalid_server(client):
    response = client.post(
        "/api/servers",
        json={"hostname": "web-01"}
    )

    assert response.status_code == 400


def test_server_not_found(client):
    response = client.get("/api/servers/999")

    assert response.status_code == 404


def test_duplicate_server(client):
    data = {
        "hostname": "web-01",
        "ip_address": "192.168.10.10",
        "environment": "dev"
    }

    client.post("/api/servers", json=data)

    response = client.post("/api/servers", json=data)

    assert response.status_code == 409


def test_update_server(client):
    created = client.post(
        "/api/servers",
        json={
            "hostname": "web-01",
            "ip_address": "192.168.10.10",
            "environment": "dev"
        }
    )

    server_id = created.json["id"]

    response = client.put(
        f"/api/servers/{server_id}",
        json={"status": "inactive"}
    )

    assert response.status_code == 200
    assert response.json["status"] == "inactive"


def test_delete_server(client):
    created = client.post(
        "/api/servers",
        json={
            "hostname": "web-01",
            "ip_address": "192.168.10.10",
            "environment": "dev"
        }
    )

    server_id = created.json["id"]

    response = client.delete(
        f"/api/servers/{server_id}"
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/servers/{server_id}"
    )

    assert response.status_code == 404


def test_stats(client):
    client.post(
        "/api/servers",
        json={
            "hostname": "db-01",
            "ip_address": "192.168.10.20",
            "environment": "prod"
        }
    )

    response = client.get("/api/stats")

    assert response.status_code == 200
    assert response.json["total"] == 1
    assert response.json["production"] == 1