from sqlalchemy import Column, String, Integer, Text, DateTime, JSON, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
import datetime

Base = declarative_base()


class Run(Base):
    __tablename__ = "runs"

    id = Column(String, primary_key=True)
    niche = Column(String, nullable=False)
    target_audience = Column(String, nullable=True)
    status = Column(String, default="pending")
    current_node = Column(String, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    assets = relationship("Asset", back_populates="run", uselist=False)
    traction_metrics = relationship("TractionMetric", back_populates="run", order_by="TractionMetric.recorded_at.desc()")


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String, ForeignKey("runs.id"), nullable=False, unique=True)
    landing_page = Column(Text, nullable=True)
    ad_copy = Column(JSON, nullable=True)
    content_calendar = Column(JSON, nullable=True)
    competitor_report = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    run = relationship("Run", back_populates="assets")


class TractionMetric(Base):
    __tablename__ = "traction_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String, ForeignKey("runs.id"), nullable=False)
    source = Column(String, default="manual")
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)
    ctr = Column(Float, default=0.0)
    conversion_rate = Column(Float, default=0.0)
    notes = Column(Text, nullable=True)
    recorded_at = Column(DateTime, default=datetime.datetime.utcnow)

    run = relationship("Run", back_populates="traction_metrics")
