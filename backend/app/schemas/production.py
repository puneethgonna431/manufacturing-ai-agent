from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class MachineStatus(str, Enum):
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"
    WARNING = "WARNING"
    MAINTENANCE = "MAINTENANCE"

class ProductionBase(BaseModel):
    machine_code: str = Field(..., description="Unique machine code")
    machine_name: str = Field(..., description="Name of the machine")
    production_line: str = Field(..., description="Production line identifier")
    temperature: float = Field(0.0, description="Current temperature")
    status: MachineStatus = Field(default=MachineStatus.STOPPED, description="Status of the machine")
    output_units: int = Field(0, ge=0, description="Total output units produced")

class ProductionCreate(ProductionBase):
    pass

class ProductionUpdate(BaseModel):
    machine_code: Optional[str] = None
    machine_name: Optional[str] = None
    production_line: Optional[str] = None
    temperature: Optional[float] = None
    status: Optional[MachineStatus] = None
    output_units: Optional[int] = Field(None, ge=0)

class ProductionResponse(ProductionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class MachineStatusResponse(BaseModel):
    machine_code: str
    status: str
    temperature: float
    output_units: int
