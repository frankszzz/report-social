"""
API Routes for Marketing Analytics
"""
from datetime import date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.database import get_db
from app.services.analytics_service import AnalyticsService


router = APIRouter(prefix="/api", tags=["analytics"])


# Pydantic models for request/response
class DateRangeQuery(BaseModel):
    start_date: date
    end_date: date
    platform: Optional[str] = None


class CampaignPerformance(BaseModel):
    campaign_id: int
    campaign_name: str
    platform: str
    total_impressions: int
    total_clicks: int
    total_spend: float
    total_conversions: int
    total_revenue: float
    ctr: float
    cpc: float
    roas: float


class FunnelMetrics(BaseModel):
    impressions: int
    clicks: int
    conversions: int
    revenue: float
    click_rate: float
    conversion_rate: float
    revenue_per_conversion: float


class KPISummary(BaseModel):
    total_spend: float
    total_revenue: float
    total_conversions: int
    roas: float
    cpa: float
    overall_ctr: float


class Anomaly(BaseModel):
    date: date
    metric: str
    value: float
    expected_value: float
    deviation: float
    severity: str


# Routes
@router.get("/campaigns", response_model=List[CampaignPerformance])
async def get_campaigns(
    start_date: date = Query(..., description="Start date for metrics"),
    end_date: date = Query(..., description="End date for metrics"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get campaign performance metrics for the specified date range
    """
    service = AnalyticsService(db)
    try:
        campaigns = await service.get_campaign_performance(
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )
        return campaigns
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/funnel", response_model=FunnelMetrics)
async def get_funnel(
    start_date: date = Query(..., description="Start date for metrics"),
    end_date: date = Query(..., description="End date for metrics"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get marketing funnel metrics
    """
    service = AnalyticsService(db)
    try:
        funnel = await service.get_funnel_metrics(
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )
        return funnel
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/kpis", response_model=KPISummary)
async def get_kpis(
    start_date: date = Query(..., description="Start date for metrics"),
    end_date: date = Query(..., description="End date for metrics"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get KPI summary for the specified date range
    """
    service = AnalyticsService(db)
    try:
        kpis = await service.get_kpi_summary(
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )
        return kpis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/anomalies", response_model=List[Anomaly])
async def get_anomalies(
    start_date: date = Query(..., description="Start date for metrics"),
    end_date: date = Query(..., description="End date for metrics"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    db: AsyncSession = Depends(get_db)
):
    """
    Detect anomalies in metrics for the specified date range
    """
    service = AnalyticsService(db)
    try:
        anomalies = await service.detect_anomalies(
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )
        return anomalies
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ads")
async def get_ads(
    start_date: date = Query(..., description="Start date for metrics"),
    end_date: date = Query(..., description="End date for metrics"),
    campaign_id: Optional[int] = Query(None, description="Filter by campaign ID"),
    adset_id: Optional[int] = Query(None, description="Filter by adset ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get ad-level performance metrics
    """
    service = AnalyticsService(db)
    try:
        ads = await service.get_ad_performance(
            start_date=start_date,
            end_date=end_date,
            campaign_id=campaign_id,
            adset_id=adset_id
        )
        return ads
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/etl/trigger")
async def trigger_etl(
    platform: str = Query(..., description="Platform to trigger ETL for (google/meta/tiktok/store)")
):
    """
    Trigger ETL job for a specific platform
    """
    # This would integrate with Airflow API to trigger DAGs
    # For now, return a placeholder response
    return {
        "status": "triggered",
        "platform": platform,
        "message": f"ETL job for {platform} has been queued"
    }
