from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func

from app.database import Base


class DatasetRecord(Base):

    __tablename__ = "dataset_records"

    id = Column(Integer, primary_key=True, index=True)

    dataset_name = Column(String(100), nullable=False)

    file_name = Column(String(255))

    record_count = Column(Integer, default=0)

    source = Column(String(255))

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class RecommendationRecord(Base):

    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)

    nitrogen = Column(Float)

    phosphorus = Column(Float)

    potassium = Column(Float)

    ph = Column(Float)

    rainfall = Column(Float)

    temperature = Column(Float)

    recommended_crop = Column(String(100))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )