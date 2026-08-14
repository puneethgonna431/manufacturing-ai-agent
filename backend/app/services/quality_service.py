from sqlalchemy.orm import Session
from app.models.quality import Quality
from app.schemas.quality import QualityCreate, QualityUpdate, QualityStatusResponse
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

class QualityService:
    @staticmethod
    def get_all(db: Session):
        return db.query(Quality).all()

    @staticmethod
    def get_by_id(db: Session, quality_id: int):
        return db.query(Quality).filter(Quality.id == quality_id).first()

    @staticmethod
    def get_by_batch_code(db: Session, batch_code: str):
        return db.query(Quality).filter(Quality.batch_code == batch_code).first()

    @staticmethod
    def create(db: Session, item: QualityCreate):
        db_item = Quality(**item.model_dump())
        db.add(db_item)
        try:
            db.commit()
            db.refresh(db_item)
            return db_item
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=400, detail="Batch code already exists")

    @staticmethod
    def update(db: Session, quality_id: int, item: QualityUpdate):
        db_item = QualityService.get_by_id(db, quality_id)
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
            raise HTTPException(status_code=400, detail="Batch code already exists")

    @staticmethod
    def delete(db: Session, quality_id: int):
        db_item = QualityService.get_by_id(db, quality_id)
        if db_item:
            db.delete(db_item)
            db.commit()
            return True
        return False

    @staticmethod
    def get_quality_status(db: Session, quality_id: int):
        db_item = QualityService.get_by_id(db, quality_id)
        if not db_item:
            return None

        return QualityStatusResponse(
            batch_code=db_item.batch_code,
            product_code=db_item.product_code,
            quality_status=db_item.quality_status,
            defect_count=db_item.defect_count
        )
