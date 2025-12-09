from abc import ABC, abstractmethod
from typing import List, Dict, Any
import pandas as pd
from datetime import date

class BaseFetcher(ABC):
    """
    Abstract base class for all data fetchers.
    """
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name

    @abstractmethod
    async def fetch_daily_metrics(self, start_date: date, end_date: date) -> pd.DataFrame:
        """
        Fetches daily metrics for the specified date range.
        Returns a DataFrame with columns matching the fact_daily_metrics schema.
        """
        pass

    @abstractmethod
    async def fetch_campaigns(self) -> List[Dict[str, Any]]:
        """
        Fetches dimension data for campaigns.
        """
        pass
    
    @abstractmethod
    async def fetch_adsets(self) -> List[Dict[str, Any]]:
        """
        Fetches dimension data for adsets.
        """
        pass

    @abstractmethod
    async def fetch_ads(self) -> List[Dict[str, Any]]:
        """
        Fetches dimension data for ads.
        """
        pass
