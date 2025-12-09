"""
Metrics Repository - Data access for fact_daily_metrics table
"""
from datetime import date
from typing import List, Dict, Any, Optional
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession


class MetricsRepository:
    """Repository for accessing metrics data"""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def get_daily_metrics(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None,
        campaign_id: Optional[int] = None,
        adset_id: Optional[int] = None,
        ad_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch daily metrics with optional filters
        """
        query = """
            SELECT
                date,
                platform,
                campaign_id,
                adset_id,
                ad_id,
                impressions,
                clicks,
                spend,
                conversions,
                revenue
            FROM fact_daily_metrics
            WHERE date BETWEEN :start_date AND :end_date
        """

        params = {
            "start_date": start_date,
            "end_date": end_date
        }

        if platform:
            query += " AND platform = :platform"
            params["platform"] = platform

        if campaign_id:
            query += " AND campaign_id = :campaign_id"
            params["campaign_id"] = campaign_id

        if adset_id:
            query += " AND adset_id = :adset_id"
            params["adset_id"] = adset_id

        if ad_id:
            query += " AND ad_id = :ad_id"
            params["ad_id"] = ad_id

        query += " ORDER BY date DESC"

        result = await self.db.execute(query, params)
        rows = result.fetchall()

        return [dict(row._mapping) for row in rows]

    async def get_aggregated_metrics(
        self,
        start_date: date,
        end_date: date,
        group_by: List[str],
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get aggregated metrics grouped by specified dimensions
        """
        group_fields = ", ".join(group_by)

        query = f"""
            SELECT
                {group_fields},
                SUM(impressions) as total_impressions,
                SUM(clicks) as total_clicks,
                SUM(spend) as total_spend,
                SUM(conversions) as total_conversions,
                SUM(revenue) as total_revenue,
                CASE WHEN SUM(impressions) > 0
                    THEN (SUM(clicks)::float / SUM(impressions)) * 100
                    ELSE 0
                END as ctr,
                CASE WHEN SUM(clicks) > 0
                    THEN SUM(spend)::float / SUM(clicks)
                    ELSE 0
                END as cpc,
                CASE WHEN SUM(revenue) > 0
                    THEN (SUM(spend)::float / SUM(revenue)) * 100
                    ELSE 0
                END as roas
            FROM fact_daily_metrics
            WHERE date BETWEEN :start_date AND :end_date
        """

        params = {
            "start_date": start_date,
            "end_date": end_date
        }

        if platform:
            query += " AND platform = :platform"
            params["platform"] = platform

        query += f" GROUP BY {group_fields}"
        query += " ORDER BY total_spend DESC"

        result = await self.db.execute(query, params)
        rows = result.fetchall()

        return [dict(row._mapping) for row in rows]
