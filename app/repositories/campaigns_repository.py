"""
Campaigns Repository - Data access for dimension tables
"""
from typing import List, Dict, Any, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class CampaignsRepository:
    """Repository for accessing campaign dimension data"""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def get_campaigns(
        self,
        platform: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all campaigns with optional filters"""
        query = """
            SELECT
                campaign_id,
                campaign_name,
                platform,
                status,
                objective,
                created_at
            FROM dim_campaigns
            WHERE 1=1
        """

        params = {}

        if platform:
            query += " AND platform = :platform"
            params["platform"] = platform

        if status:
            query += " AND status = :status"
            params["status"] = status

        query += " ORDER BY created_at DESC"

        result = await self.db.execute(query, params)
        rows = result.fetchall()

        return [dict(row._mapping) for row in rows]

    async def get_campaign_by_id(self, campaign_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific campaign by ID"""
        query = """
            SELECT
                campaign_id,
                campaign_name,
                platform,
                status,
                objective,
                created_at
            FROM dim_campaigns
            WHERE campaign_id = :campaign_id
        """

        result = await self.db.execute(query, {"campaign_id": campaign_id})
        row = result.fetchone()

        return dict(row._mapping) if row else None

    async def get_adsets(
        self,
        campaign_id: Optional[int] = None,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all ad sets with optional filters"""
        query = """
            SELECT
                adset_id,
                adset_name,
                campaign_id,
                platform,
                status,
                created_at
            FROM dim_adsets
            WHERE 1=1
        """

        params = {}

        if campaign_id:
            query += " AND campaign_id = :campaign_id"
            params["campaign_id"] = campaign_id

        if platform:
            query += " AND platform = :platform"
            params["platform"] = platform

        query += " ORDER BY created_at DESC"

        result = await self.db.execute(query, params)
        rows = result.fetchall()

        return [dict(row._mapping) for row in rows]

    async def get_ads(
        self,
        adset_id: Optional[int] = None,
        campaign_id: Optional[int] = None,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all ads with optional filters"""
        query = """
            SELECT
                ad_id,
                ad_name,
                adset_id,
                campaign_id,
                platform,
                status,
                creative_type,
                created_at
            FROM dim_ads
            WHERE 1=1
        """

        params = {}

        if adset_id:
            query += " AND adset_id = :adset_id"
            params["adset_id"] = adset_id

        if campaign_id:
            query += " AND campaign_id = :campaign_id"
            params["campaign_id"] = campaign_id

        if platform:
            query += " AND platform = :platform"
            params["platform"] = platform

        query += " ORDER BY created_at DESC"

        result = await self.db.execute(query, params)
        rows = result.fetchall()

        return [dict(row._mapping) for row in rows]
