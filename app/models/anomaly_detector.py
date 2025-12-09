import pandas as pd
import numpy as np
from typing import List, Dict

class AnomalyDetector:
    """
    Detects anomalies in time-series data using statistical methods.
    """
    
    @staticmethod
    def detect_anomalies(df: pd.DataFrame, metric: str, threshold_std: float = 2.0) -> pd.DataFrame:
        """
        Detects anomalies using Z-score or Moving Average.
        """
        if df.empty or metric not in df.columns:
            return df
            
        # Sort by date
        df = df.sort_values('date')
        
        # Calculate Moving Average and Std Dev
        df['rolling_mean'] = df[metric].rolling(window=7, min_periods=1).mean()
        df['rolling_std'] = df[metric].rolling(window=7, min_periods=1).std()
        
        # Calculate Z-Score
        df['z_score'] = (df[metric] - df['rolling_mean']) / df['rolling_std']
        
        # Flag anomalies
        df['is_anomaly'] = np.abs(df['z_score']) > threshold_std
        
        # Determine direction
        df['anomaly_type'] = df.apply(
            lambda x: 'spike' if x['z_score'] > threshold_std else ('drop' if x['z_score'] < -threshold_std else 'normal'), 
            axis=1
        )
        
        return df[df['is_anomaly']]

    @staticmethod
    def check_rules(df: pd.DataFrame) -> List[Dict]:
        """
        Checks specific business rules (e.g., CPA > X).
        """
        alerts = []
        # Example rule: ROAS drop > 20% WoW
        # Implementation would go here
        return alerts
