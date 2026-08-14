import os
from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine
from app.db.base import Base
from app.models.inventory import Inventory
from app.models.production import Production
from app.models.quality import Quality

def seed_data():
    print("Initializing database...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(Inventory).first() is not None:
            print("Database already seeded. Skipping.")
            return

        print("Seeding Inventory...")
        inventory_items = [
            Inventory(product_code="PCM-500", product_name="Paracetamol 500mg", current_stock=1200, minimum_stock=2000, warehouse="HYD-01", unit="units"),
            Inventory(product_code="IBU-400", product_name="Ibuprofen 400mg", current_stock=5000, minimum_stock=1500, warehouse="HYD-01", unit="units"),
            Inventory(product_code="VIT-C-1000", product_name="Vitamin C 1000mg", current_stock=3000, minimum_stock=1000, warehouse="BOM-02", unit="units")
        ]
        db.bulk_save_objects(inventory_items)

        print("Seeding Production...")
        production_machines = [
            Production(machine_code="M-101", machine_name="Mixer A", production_line="LINE-A", temperature=45.5, status="RUNNING", output_units=5000),
            Production(machine_code="M-102", machine_name="Blender B", production_line="LINE-B", temperature=87.0, status="WARNING", output_units=850),
            Production(machine_code="M-103", machine_name="Packager C", production_line="LINE-C", temperature=22.0, status="STOPPED", output_units=0),
            Production(machine_code="M-104", machine_name="Filler D", production_line="LINE-A", temperature=30.0, status="MAINTENANCE", output_units=12000)
        ]
        db.bulk_save_objects(production_machines)

        print("Seeding Quality...")
        quality_batches = [
            Quality(batch_code="BATCH-2026-0812-01", product_code="PCM-500", quality_status="PASSED", inspection_result="Approved", defect_count=0),
            Quality(batch_code="BATCH-2026-0812-02", product_code="IBU-400", quality_status="FAILED", inspection_result="Weight variation", defect_count=15),
            Quality(batch_code="BATCH-2026-0812-03", product_code="VIT-C-1000", quality_status="PENDING", inspection_result=None, defect_count=0),
            Quality(batch_code="BATCH-2026-0812-04", product_code="PCM-500", quality_status="HOLD", inspection_result="Awaiting lab results", defect_count=0)
        ]
        db.bulk_save_objects(quality_batches)

        db.commit()
        print("Seed data inserted successfully.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
