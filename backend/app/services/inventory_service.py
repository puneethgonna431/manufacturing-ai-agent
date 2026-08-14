from sqlalchemy.orm import Session
from app.models.inventory import Inventory
from app.schemas.inventory import InventoryCreate, InventoryUpdate, StockStatusResponse
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

class InventoryService:
    @staticmethod
    def get_all(db: Session):
        return db.query(Inventory).all()

    @staticmethod
    def get_by_id(db: Session, inventory_id: int):
        return db.query(Inventory).filter(Inventory.id == inventory_id).first()

    @staticmethod
    def get_by_product_code(db: Session, product_code: str):
        return db.query(Inventory).filter(Inventory.product_code == product_code).first()

    @staticmethod
    def create(db: Session, item: InventoryCreate):
        db_item = Inventory(**item.model_dump())
        db.add(db_item)
        try:
            db.commit()
            db.refresh(db_item)
            return db_item
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Product code already exists")

    @staticmethod
    def update(db: Session, inventory_id: int, item: InventoryUpdate):
        db_item = InventoryService.get_by_id(db, inventory_id)
        if not db_item:
            return None

        update_data = item.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_item, key, value)

        try:
            db.commit()
            db.refresh(db_item)
            return db_item
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Product code already exists")

    @staticmethod
    def delete(db: Session, inventory_id: int):
        db_item = InventoryService.get_by_id(db, inventory_id)
        if db_item:
            db.delete(db_item)
            db.commit()
            return True
        return False

    @staticmethod
    def get_stock_status(db: Session, inventory_id: int):
        db_item = InventoryService.get_by_id(db, inventory_id)
        if not db_item:
            return None

        status = "LOW_STOCK" if db_item.current_stock < db_item.minimum_stock else "NORMAL"

        return StockStatusResponse(
            product_code=db_item.product_code,
            current_stock=db_item.current_stock,
            minimum_stock=db_item.minimum_stock,
            status=status
        )
