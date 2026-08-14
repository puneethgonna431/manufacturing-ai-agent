from sqlalchemy import Column, Integer, String, DateTime, Date
from sqlalchemy.sql import func
from app.db.base import Base

class Quality(Base):
    __tablename__ = "quality"

    id = Column(Integer, primary_key=True, index=True)
    batch_code = Column(String, unique=True, index=True, nullable=False)
    product_code = Column(String, nullable=False)
    quality_status = Column(String, nullable=False, default="PENDING") # PASSED, FAILED, PENDING, HOLD
    inspection_result = Column(String, nullable=True)
    defect_count = Column(Integer, nullable=False, default=0)
    inspection_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
