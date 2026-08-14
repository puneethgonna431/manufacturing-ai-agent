from sqlalchemy.orm import Session
from app.models.production import Production
from app.schemas.production import ProductionCreate, ProductionUpdate, MachineStatusResponse
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

class ProductionService:
    @staticmethod
    def get_all(db: Session):
        return db.query(Production).all()

    @staticmethod
    def get_by_id(db: Session, production_id: int):
        return db.query(Production).filter(Production.id == production_id).first()

    @staticmethod
    def get_by_machine_code(db: Session, machine_code: str):
        return db.query(Production).filter(Production.machine_code == machine_code).first()

    @staticmethod
    def create(db: Session, item: ProductionCreate):
        db_item = Production(**item.model_dump())
        db.add(db_item)
        try:
            db.commit()
            db.refresh(db_item)
            return db_item
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Machine code already exists")

    @staticmethod
    def update(db: Session, production_id: int, item: ProductionUpdate):
        db_item = ProductionService.get_by_id(db, production_id)
        if not db_item:
            return None

        update_data = item.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if isinstance(value, str) and hasattr(value, "value"): # Handle Enum if needed
                setattr(db_item, key, value.value)
            else:
                setattr(db_item, key, value)

        try:
            db.commit()
            db.refresh(db_item)
            return db_item
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Machine code already exists")

    @staticmethod
    def delete(db: Session, production_id: int):
        db_item = ProductionService.get_by_id(db, production_id)
        if db_item:
            db.delete(db_item)
            db.commit()
            return True
        return False

    @staticmethod
    def get_machine_status(db: Session, production_id: int):
        db_item = ProductionService.get_by_id(db, production_id)
        if not db_item:
            return None

        return MachineStatusResponse(
            machine_code=db_item.machine_code,
            status=db_item.status,
            temperature=db_item.temperature,
            output_units=db_item.output_units
        )
