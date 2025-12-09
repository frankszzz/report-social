"""
Analytics Service - Business logic for analytics operations
"""
from datetime import date
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.metrics_repository import MetricsRepository
from app.repositories.campaigns_repository import CampaignsRepository
from app.models.kpi_engine import KPIEngine
from app.models.funnel import FunnelModel
from app.models.anomaly_detector import AnomalyDetector


class AnalyticsService:
    """Service layer for analytics operations"""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session
        self.metrics_repo = MetricsRepository(db_session)
        self.campaigns_repo = CampaignsRepository(db_session)
        self.kpi_engine = KPIEngine()
        self.funnel_model = FunnelModel()
        self.anomaly_detector = AnomalyDetector()

    async def get_campaign_performance(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get campaign performance metrics"""
        metrics = await self.metrics_repo.get_aggregated_metrics(
            start_date=start_date,
            end_date=end_date,
            group_by=["platform", "campaign_id"],
            platform=platform
        )

        # Enrich with campaign names
        campaigns = await self.campaigns_repo.get_campaigns(platform=platform)
        campaign_map = {c["campaign_id"]: c["campaign_name"] for c in campaigns}

        for metric in metrics:
            metric["campaign_name"] = campaign_map.get(metric["campaign_id"], "Unknown")

        return metrics

    async def get_funnel_metrics(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get funnel analysis metrics"""
        metrics = await self.metrics_repo.get_daily_metrics(
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )

        # Calculate funnel using the model
        funnel_data = self.funnel_model.calculate_funnel(metrics)

        return funnel_data

    async def get_kpi_summary(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get KPI summary metrics"""
        metrics = await self.metrics_repo.get_aggregated_metrics(
            start_date=start_date,
            end_date=end_date,
            group_by=["platform"],
            platform=platform
        )

        if not metrics:
            return {}

        # Use first aggregated row for overall KPIs
        data = metrics[0] if metrics else {}

        # Calculate KPIs using the engine
        kpis = self.kpi_engine.calculate_kpis(data)

        return kpis

    async def detect_anomalies(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Detect anomalies in metrics"""
        metrics = await self.metrics_repo.get_daily_metrics(
            start_date=start_date,
            end_date=end_date,
            platform=platform
        )

        # Detect anomalies using the model
        anomalies = self.anomaly_detector.detect(metrics)

        return anomalies

    async def get_ad_performance(
        self,
        start_date: date,
        end_date: date,
        campaign_id: Optional[int] = None,
        adset_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Get ad-level performance metrics"""
        metrics = await self.metrics_repo.get_aggregated_metrics(
            start_date=start_date,
            end_date=end_date,
            group_by=["ad_id"],
            platform=None
        )

        # Enrich with ad details
        ads = await self.campaigns_repo.get_ads(
            campaign_id=campaign_id,
            adset_id=adset_id
        )
        ad_map = {a["ad_id"]: a for a in ads}

        for metric in metrics:
            ad_info = ad_map.get(metric["ad_id"], {})
            metric["ad_name"] = ad_info.get("ad_name", "Unknown")
            metric["creative_type"] = ad_info.get("creative_type", "Unknown")

        return metrics
