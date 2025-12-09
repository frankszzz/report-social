from typing import Dict, List
import pandas as pd

class FunnelModel:
    """
    Models the marketing funnel stages.
    """
    
    STAGES = [
        'impressions',
        'clicks',
        'sessions',
        'view_item', # If available
        'add_to_cart',
        'checkout',
        'purchase'
    ]

    @staticmethod
    def get_funnel_data(df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepares data for funnel visualization.
        """
        # Aggregate totals for the period
        totals = df[FunnelModel.STAGES].sum().reset_index()
        totals.columns = ['stage', 'value']
        
        # Calculate drop-off
        totals['next_value'] = totals['value'].shift(-1)
        totals['drop_off_pct'] = ((totals['value'] - totals['next_value']) / totals['value']).fillna(0) * 100
        totals['conversion_rate'] = (totals['value'] / totals['value'].iloc[0]).fillna(0) * 100
        
        return totals

    @staticmethod
    def get_conversion_rates(df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculates conversion rates between key stages.
        """
        sums = df.sum()
        return {
            'click_to_session': (sums.get('sessions', 0) / sums.get('clicks', 1)) * 100,
            'session_to_cart': (sums.get('add_to_cart', 0) / sums.get('sessions', 1)) * 100,
            'cart_to_checkout': (sums.get('checkout', 0) / sums.get('add_to_cart', 1)) * 100,
            'checkout_to_purchase': (sums.get('purchases', 0) / sums.get('checkout', 1)) * 100
        }
