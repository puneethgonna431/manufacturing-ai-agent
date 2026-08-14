def test_create_production(client):
    response = client.post("/api/v1/production/", json={
        "machine_code": "M-TEST-01",
        "machine_name": "Test Machine 1",
        "production_line": "LINE-T",
        "temperature": 50.5,
        "status": "RUNNING",
        "output_units": 100
    })
    assert response.status_code == 201
    assert response.json()["machine_code"] == "M-TEST-01"

def test_get_machine_status(client):
    res = client.post("/api/v1/production/", json={
        "machine_code": "M-TEST-02",
        "machine_name": "Test Machine 2",
        "production_line": "LINE-T",
        "temperature": 90.0,
        "status": "WARNING",
        "output_units": 500
    })
    machine_id = res.json()["id"]

    response = client.get(f"/api/v1/production/{machine_id}/status")
    assert response.status_code == 200
    assert response.json()["status"] == "WARNING"
    assert response.json()["temperature"] == 90.0

def test_invalid_status_enum(client):
    response = client.post("/api/v1/production/", json={
        "machine_code": "M-TEST-03",
        "machine_name": "Test Machine 3",
        "production_line": "LINE-T",
        "temperature": 50.5,
        "status": "BROKEN", # Invalid status
        "output_units": 100
    })
    assert response.status_code == 422
