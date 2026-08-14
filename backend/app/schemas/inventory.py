from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional

class InventoryBase(BaseModel):
    product_code: str = Field(..., description="Unique product code")
    product_name: str = Field(..., description="Name of the product")
    current_stock: int = Field(..., ge=0, description="Current stock, cannot be negative")
    minimum_stock: int = Field(..., ge=0, description="Minimum threshold stock, cannot be negative")
    warehouse: str = Field(..., description="Warehouse location")
    unit: str = Field(..., description="Unit of measurement")

class InventoryCreate(InventoryBase):
    pass

class InventoryUpdate(BaseModel):
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    current_stock: Optional[int] = Field(None, ge=0)
    minimum_stock: Optional[int] = Field(None, ge=0)
    warehouse: Optional[str] = None
    unit: Optional[str] = None

class InventoryResponse(InventoryBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class StockStatusResponse(BaseModel):
    product_code: str
    current_stock: int
    minimum_stock: int
    status: str = Field(..., description="Status can be NORMAL or LOW_STOCK")
