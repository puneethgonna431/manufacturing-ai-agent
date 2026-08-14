def test_create_inventory(client):
    response = client.post("/api/v1/inventory/", json={
        "product_code": "TEST-01",
        "product_name": "Test Product",
        "current_stock": 100,
        "minimum_stock": 50,
        "warehouse": "W-01",
        "unit": "kg"
    })
    assert response.status_code == 201
    assert response.json()["product_code"] == "TEST-01"

def test_get_inventory(client):
    client.post("/api/v1/inventory/", json={
        "product_code": "TEST-02",
        "product_name": "Test Product 2",
        "current_stock": 10,
        "minimum_stock": 50,
        "warehouse": "W-01",
        "unit": "kg"
    })

    response = client.get("/api/v1/inventory/")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_get_inventory_by_code(client):
    client.post("/api/v1/inventory/", json={
        "product_code": "TEST-03",
        "product_name": "Test Product 3",
        "current_stock": 10,
        "minimum_stock": 50,
        "warehouse": "W-01",
        "unit": "kg"
    })

    response = client.get("/api/v1/inventory/product/TEST-03")
    assert response.status_code == 200
    assert response.json()["product_code"] == "TEST-03"

def test_stock_status_low(client):
    res = client.post("/api/v1/inventory/", json={
        "product_code": "TEST-04",
        "product_name": "Test Product 4",
        "current_stock": 10,
        "minimum_stock": 50,
        "warehouse": "W-01",
        "unit": "kg"
    })
    item_id = res.json()["id"]

    response = client.get(f"/api/v1/inventory/{item_id}/stock-status")
    assert response.status_code == 200
    assert response.json()["status"] == "LOW_STOCK"

def test_negative_stock_validation(client):
    response = client.post("/api/v1/inventory/", json={
        "product_code": "TEST-05",
        "product_name": "Test Product 5",
        "current_stock": -10,
        "minimum_stock": 50,
        "warehouse": "W-01",
        "unit": "kg"
    })
    assert response.status_code == 422

def test_duplicate_product_code(client):
    payload = {
        "product_code": "TEST-06",
        "product_name": "Test Product 6",
        "current_stock": 100,
        "minimum_stock": 50,
        "warehouse": "W-01",
        "unit": "kg"
    }
    client.post("/api/v1/inventory/", json=payload)
    response = client.post("/api/v1/inventory/", json=payload)
    assert response.status_code == 400
