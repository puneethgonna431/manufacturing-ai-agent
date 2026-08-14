from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.sql import func
from app.db.base import Base

class Production(Base):
    __tablename__ = "production"

    id = Column(Integer, primary_key=True, index=True)
    machine_code = Column(String, unique=True, index=True, nullable=False)
    machine_name = Column(String, nullable=False)
    production_line = Column(String, nullable=False)
    temperature = Column(Float, nullable=False, default=0.0)
    status = Column(String, nullable=False, default="STOPPED") # RUNNING, STOPPED, WARNING, MAINTENANCE
    output_units = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
