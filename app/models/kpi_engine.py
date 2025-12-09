from typing import Dict, Any, List
import pandas as pd

class KPIEngine:
    """
    Calculates standard and custom marketing KPIs.
    """

    @staticmethod
    def calculate_kpis(df: pd.DataFrame) -> pd.DataFrame:
        """
        Expects a DataFrame with columns: 
        impressions, clicks, spend, conversions, conversion_value, sessions, etc.
        """
        if df.empty:
            return df

        # Traffic
        df['ctr'] = (df['clicks'] / df['impressions']).fillna(0) * 100
        df['cpc'] = (df['spend'] / df['clicks']).fillna(0)
        df['cpm'] = (df['spend'] / df['impressions']).fillna(0) * 1000

        # Conversion
        df['cvr'] = (df['conversions'] / df['clicks']).fillna(0) * 100 # Platform CVR
        df['cpa'] = (df['spend'] / df['conversions']).fillna(0)
        
        # Financial
        df['roas'] = (df['conversion_value'] / df['spend']).fillna(0)
        df['aov'] = (df['conversion_value'] / df['conversions']).fillna(0)

        # Advanced / Custom
        # Assuming we have session data joined
        if 'sessions' in df.columns:
             df['session_cvr'] = (df['conversions'] / df['sessions']).fillna(0) * 100
        
        return df

    @staticmethod
    def aggregate_by(df: pd.DataFrame, group_cols: List[str]) -> pd.DataFrame:
        """
        Aggregates metrics by specified columns (e.g., ['date', 'campaign_id'])
        """
        agg_dict = {
            'impressions': 'sum',
            'clicks': 'sum',
            'spend': 'sum',
            'conversions': 'sum',
            'conversion_value': 'sum',
            'sessions': 'sum',
            'add_to_cart': 'sum',
            'checkouts': 'sum',
            'purchases': 'sum',
            'revenue': 'sum',
            'orders': 'sum'
        }
        # Only aggregate columns that exist
        valid_agg_dict = {k: v for k, v in agg_dict.items() if k in df.columns}
        
        return df.groupby(group_cols).agg(valid_agg_dict).reset_index()
