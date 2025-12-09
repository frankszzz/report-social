"""
API Client for connecting Streamlit to FastAPI backend
"""
import os
import requests
from typing import Optional, List, Dict, Any
from datetime import date


class APIClient:
    """Client for interacting with the FastAPI backend"""

    def __init__(self):
        self.base_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        self.api_base = f"{self.base_url}/api"

    def get_campaigns(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get campaign performance metrics"""
        params = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        if platform:
            params["platform"] = platform

        response = requests.get(f"{self.api_base}/campaigns", params=params)
        response.raise_for_status()
        return response.json()

    def get_funnel(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get funnel metrics"""
        params = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        if platform:
            params["platform"] = platform

        response = requests.get(f"{self.api_base}/funnel", params=params)
        response.raise_for_status()
        return response.json()

    def get_kpis(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get KPI summary"""
        params = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        if platform:
            params["platform"] = platform

        response = requests.get(f"{self.api_base}/kpis", params=params)
        response.raise_for_status()
        return response.json()

    def get_anomalies(
        self,
        start_date: date,
        end_date: date,
        platform: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get detected anomalies"""
        params = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        if platform:
            params["platform"] = platform

        response = requests.get(f"{self.api_base}/anomalies", params=params)
        response.raise_for_status()
        return response.json()

    def get_ads(
        self,
        start_date: date,
        end_date: date,
        campaign_id: Optional[int] = None,
        adset_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Get ad performance metrics"""
        params = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        if campaign_id:
            params["campaign_id"] = campaign_id
        if adset_id:
            params["adset_id"] = adset_id

        response = requests.get(f"{self.api_base}/ads", params=params)
        response.raise_for_status()
        return response.json()

    def trigger_etl(self, platform: str) -> Dict[str, Any]:
        """Trigger ETL job for a platform"""
        params = {"platform": platform}
        response = requests.post(f"{self.api_base}/etl/trigger", params=params)
        response.raise_for_status()
        return response.json()

    def health_check(self) -> Dict[str, Any]:
        """Check if the backend is healthy"""
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
