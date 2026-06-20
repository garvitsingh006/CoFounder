from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class NewRunRequest(BaseModel):
    niche: str = Field(..., description="Business idea or niche")
    target_audience: Optional[str] = Field(None, description="Target audience description")


class RunResponse(BaseModel):
    id: str
    niche: str
    target_audience: Optional[str]
    status: str
    current_node: Optional[str]
    error: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AssetResponse(BaseModel):
    run_id: str
    landing_page: Optional[str]
    ad_copy: Optional[dict]
    content_calendar: Optional[dict]
    competitor_report: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True


class TractionMetricRequest(BaseModel):
    source: str = "manual"
    impressions: int = 0
    clicks: int = 0
    conversions: int = 0
    revenue: float = 0.0
    notes: Optional[str] = None


class TractionMetricResponse(BaseModel):
    id: int
    run_id: str
    source: str
    impressions: int
    clicks: int
    conversions: int
    revenue: float
    ctr: float
    conversion_rate: float
    notes: Optional[str]
    recorded_at: datetime

    class Config:
        from_attributes = True


class TractionDashboardResponse(BaseModel):
    metrics: list[TractionMetricResponse]
    summary: dict
