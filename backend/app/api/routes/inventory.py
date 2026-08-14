from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas.inventory import InventoryCreate, InventoryUpdate, InventoryResponse, StockStatusResponse
from app.services.inventory_service import InventoryService

router = APIRouter()

@router.post("/", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED)
def create_inventory(item: InventoryCreate, db: Session = Depends(get_db)):
    return InventoryService.create(db, item)

@router.get("/", response_model=List[InventoryResponse])
def get_all_inventory(db: Session = Depends(get_db)):
    return InventoryService.get_all(db)

@router.get("/{id}", response_model=InventoryResponse)
def get_inventory_by_id(id: int, db: Session = Depends(get_db)):
    item = InventoryService.get_by_id(db, id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return item

@router.get("/product/{product_code}", response_model=InventoryResponse)
def get_inventory_by_product_code(product_code: str, db: Session = Depends(get_db)):
    item = InventoryService.get_by_product_code(db, product_code)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return item

@router.put("/{id}", response_model=InventoryResponse)
def update_inventory(id: int, item: InventoryUpdate, db: Session = Depends(get_db)):
    updated_item = InventoryService.update(db, id, item)
    if not updated_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return updated_item

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory(id: int, db: Session = Depends(get_db)):
    if not InventoryService.delete(db, id):
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return None

@router.get("/{id}/stock-status", response_model=StockStatusResponse)
def get_stock_status(id: int, db: Session = Depends(get_db)):
    status_response = InventoryService.get_stock_status(db, id)
    if not status_response:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return status_response
