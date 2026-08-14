def test_create_quality(client):
    response = client.post("/api/v1/quality/", json={
        "batch_code": "B-TEST-01",
        "product_code": "P-01",
        "quality_status": "PASSED",
        "inspection_result": "All good",
        "defect_count": 0
    })
    assert response.status_code == 201
    assert response.json()["batch_code"] == "B-TEST-01"

def test_get_quality_status(client):
    res = client.post("/api/v1/quality/", json={
        "batch_code": "B-TEST-02",
        "product_code": "P-01",
        "quality_status": "FAILED",
        "inspection_result": "Issues found",
        "defect_count": 5
    })
    batch_id = res.json()["id"]

    response = client.get(f"/api/v1/quality/{batch_id}/status")
    assert response.status_code == 200
    assert response.json()["quality_status"] == "FAILED"
    assert response.json()["defect_count"] == 5

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
