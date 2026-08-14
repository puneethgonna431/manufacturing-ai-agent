from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime, date
from typing import Optional
from enum import Enum

class QualityStatus(str, Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    PENDING = "PENDING"
    HOLD = "HOLD"

class QualityBase(BaseModel):
    batch_code: str = Field(..., description="Unique batch code")
    product_code: str = Field(..., description="Product code for this batch")
    quality_status: QualityStatus = Field(default=QualityStatus.PENDING, description="Current quality status")
    inspection_result: Optional[str] = Field(None, description="Detailed inspection result")
    defect_count: int = Field(0, ge=0, description="Number of defects found")
    inspection_date: Optional[date] = Field(None, description="Date of inspection")

class QualityCreate(QualityBase):
    pass

class QualityUpdate(BaseModel):
    batch_code: Optional[str] = None
    product_code: Optional[str] = None
    quality_status: Optional[QualityStatus] = None
    inspection_result: Optional[str] = None
    defect_count: Optional[int] = Field(None, ge=0)
    inspection_date: Optional[date] = None

class QualityResponse(QualityBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class QualityStatusResponse(BaseModel):
    batch_code: str
    product_code: str
    quality_status: str
    defect_count: int
