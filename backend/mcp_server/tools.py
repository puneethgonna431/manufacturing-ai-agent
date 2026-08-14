import json
from app.db.database import SessionLocal
from app.services.inventory_service import InventoryService
from app.services.production_service import ProductionService
from app.services.quality_service import QualityService

def get_inventory_status(product_code: str) -> str:
    """Fetch current inventory stock levels and threshold alerts for a specific product code."""
    db = SessionLocal()
    try:
        item = InventoryService.get_by_product_code(db, product_code)
        if not item:
            return json.dumps({"error": f"Product {product_code} not found."})
        status = InventoryService.get_stock_status(db, item.id)
        return json.dumps(status.model_dump()) if status else json.dumps({"error": "No status available."})
    except Exception as e:
        return json.dumps({"error": str(e)})
    finally:
        db.close()

def get_machine_status(machine_code: str) -> str:
    """Fetch the current status and temperature of a specific manufacturing machine."""
    db = SessionLocal()
    try:
        item = ProductionService.get_by_machine_code(db, machine_code)
        if not item:
            return json.dumps({"error": f"Machine {machine_code} not found."})
        status = ProductionService.get_status(db, item.id)
        return json.dumps(status.model_dump()) if status else json.dumps({"error": "No status available."})
    except Exception as e:
        return json.dumps({"error": str(e)})
    finally:
        db.close()

def get_quality_status(batch_code: str) -> str:
    """Fetch the quality inspection results for a specific production batch."""
    db = SessionLocal()
    try:
        item = QualityService.get_by_batch_code(db, batch_code)
        if not item:
            return json.dumps({"error": f"Batch {batch_code} not found."})
        status = QualityService.get_status(db, item.id)
        return json.dumps(status.model_dump()) if status else json.dumps({"error": "No status available."})
    except Exception as e:
        return json.dumps({"error": str(e)})
    finally:
        db.close()
