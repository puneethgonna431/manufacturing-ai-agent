from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas.production import ProductionCreate, ProductionUpdate, ProductionResponse, MachineStatusResponse
from app.services.production_service import ProductionService

router = APIRouter()

@router.post("/", response_model=ProductionResponse, status_code=status.HTTP_201_CREATED)
def create_production(item: ProductionCreate, db: Session = Depends(get_db)):
    return ProductionService.create(db, item)

@router.get("/", response_model=List[ProductionResponse])
def get_all_production(db: Session = Depends(get_db)):
    return ProductionService.get_all(db)

@router.get("/{id}", response_model=ProductionResponse)
def get_production_by_id(id: int, db: Session = Depends(get_db)):
    item = ProductionService.get_by_id(db, id)
    if not item:
        raise HTTPException(status_code=404, detail="Production record not found")
    return item

@router.get("/machine/{machine_code}", response_model=ProductionResponse)
def get_production_by_machine_code(machine_code: str, db: Session = Depends(get_db)):
    item = ProductionService.get_by_machine_code(db, machine_code)
    if not item:
        raise HTTPException(status_code=404, detail="Production record not found")
    return item

@router.put("/{id}", response_model=ProductionResponse)
def update_production(id: int, item: ProductionUpdate, db: Session = Depends(get_db)):
    updated_item = ProductionService.update(db, id, item)
    if not updated_item:
        raise HTTPException(status_code=404, detail="Production record not found")
    return updated_item

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_production(id: int, db: Session = Depends(get_db)):
    if not ProductionService.delete(db, id):
        raise HTTPException(status_code=404, detail="Production record not found")
    return None

@router.get("/{id}/status", response_model=MachineStatusResponse)
def get_machine_status(id: int, db: Session = Depends(get_db)):
    status_response = ProductionService.get_machine_status(db, id)
    if not status_response:
        raise HTTPException(status_code=404, detail="Production record not found")
    return status_response
