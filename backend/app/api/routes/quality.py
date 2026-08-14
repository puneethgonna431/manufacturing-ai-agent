from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas.quality import QualityCreate, QualityUpdate, QualityResponse, QualityStatusResponse
from app.services.quality_service import QualityService

router = APIRouter()

@router.post("/", response_model=QualityResponse, status_code=status.HTTP_201_CREATED)
def create_quality(item: QualityCreate, db: Session = Depends(get_db)):
    return QualityService.create(db, item)

@router.get("/", response_model=List[QualityResponse])
def get_all_quality(db: Session = Depends(get_db)):
    return QualityService.get_all(db)

@router.get("/{id}", response_model=QualityResponse)
def get_quality_by_id(id: int, db: Session = Depends(get_db)):
    item = QualityService.get_by_id(db, id)
    if not item:
        raise HTTPException(status_code=404, detail="Quality record not found")
    return item

@router.get("/batch/{batch_code}", response_model=QualityResponse)
def get_quality_by_batch_code(batch_code: str, db: Session = Depends(get_db)):
    item = QualityService.get_by_batch_code(db, batch_code)
    if not item:
        raise HTTPException(status_code=404, detail="Quality record not found")
    return item

@router.put("/{id}", response_model=QualityResponse)
def update_quality(id: int, item: QualityUpdate, db: Session = Depends(get_db)):
    updated_item = QualityService.update(db, id, item)
    if not updated_item:
        raise HTTPException(status_code=404, detail="Quality record not found")
    return updated_item

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quality(id: int, db: Session = Depends(get_db)):
    if not QualityService.delete(db, id):
        raise HTTPException(status_code=404, detail="Quality record not found")
    return None

@router.get("/{id}/status", response_model=QualityStatusResponse)
def get_quality_status(id: int, db: Session = Depends(get_db)):
    status_response = QualityService.get_quality_status(db, id)
    if not status_response:
        raise HTTPException(status_code=404, detail="Quality record not found")
    return status_response
