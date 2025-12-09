"""
Analytics Data Transformer
Transforms raw GA4 and Meta Ads data into the format expected by analytics_overview.py
"""
import pandas as pd
from typing import Dict, Any
from datetime import datetime, timedelta


def categorize_platform(source: str, medium: str, campaign: str = "") -> str:
    """
    Categorize traffic into platform names based on source and medium
    
    Args:
        source: Traffic source (e.g., 'google', 'facebook')
        medium: Traffic medium (e.g., 'cpc', 'organic')
        campaign: Campaign name for additional context
        
    Returns:
        Platform name (e.g., 'Google Ads', 'Meta Ads', 'Google Organic')
    """
    source_lower = str(source).lower()
    medium_lower = str(medium).lower()
    campaign_lower = str(campaign).lower()
    
    # Google Ads
    if 'google' in source_lower and ('cpc' in medium_lower or 'ppc' in medium_lower):
        return 'Google Ads'
    
    # Meta Ads (Facebook/Instagram)
    if any(x in source_lower for x in ['facebook', 'fb', 'instagram', 'ig', 'meta']):
        return 'Meta Ads'
    
    # TikTok Ads
    if 'tiktok' in source_lower:
        return 'TikTok Ads'
    
    # Google Organic
    if 'google' in source_lower and 'organic' in medium_lower:
        return 'Google Organic'
    
    # Direct traffic
    if source_lower in ['(direct)', 'direct', '(none)']:
        return 'Direct'
    
    # Referral traffic
    if 'referral' in medium_lower:
        return 'Referral'
    
    # Default
    return 'Other'


def categorize_type(platform: str, medium: str) -> str:
    """
    Categorize traffic type (CPC, CPM, Organic, Direct, Referral)
    
    Args:
        platform: Platform name
        medium: Traffic medium
        
    Returns:
        Type category
    """
    medium_lower = str(medium).lower()
    
    if platform in ['Google Ads', 'Meta Ads', 'TikTok Ads']:
        if 'cpc' in medium_lower or 'ppc' in medium_lower:
            return 'CPC'
        elif 'cpm' in medium_lower:
            return 'CPM'
        else:
            return 'CPC'  # Default for paid platforms
    elif platform == 'Google Organic':
        return 'Orgánico'
    elif platform == 'Direct':
        return 'Directo'
    elif platform == 'Referral':
        return 'Referral'
    else:
        return 'Otro'


def calculate_derived_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate derived metrics like ROAS, CPA, CTR, etc.
    
    Args:
        df: DataFrame with base metrics
        
    Returns:
        DataFrame with calculated metrics added
    """
    df = df.copy()
    
    # Ensure all required columns exist with defaults
    default_values = {
        'Sesiones': 0,
        'Usuarios': 0,
        'Pageviews': 0,
        'Conversiones': 0,
        'Ingresos (S/)': 0,
        'Inversión (S/)': 0,
        'Clicks': 0,
        'Impresiones': 0
    }
    
    for col, default_val in default_values.items():
        if col not in df.columns:
            df[col] = default_val
    
    # Ensure numeric columns
    numeric_cols = ['Sesiones', 'Usuarios', 'Pageviews', 'Conversiones', 
                   'Ingresos (S/)', 'Inversión (S/)', 'Clicks', 'Impresiones']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Calculate metrics
    df['Tasa Rebote %'] = 45.0  # GA4 doesn't provide bounce rate directly, use default
    df['Duración Promedio (seg)'] = 180  # Default session duration
    df['Tasa Conversión %'] = (df['Conversiones'] / df['Sesiones'] * 100).fillna(0).replace([float('inf'), -float('inf')], 0)
    df['CPC (S/)'] = (df['Inversión (S/)'] / df['Clicks']).fillna(0).replace([float('inf'), -float('inf')], 0)
    df['CPA (S/)'] = (df['Inversión (S/)'] / df['Conversiones']).fillna(0).replace([float('inf'), -float('inf')], 0)
    df['ROAS'] = (df['Ingresos (S/)'] / df['Inversión (S/)']).fillna(0).replace([float('inf'), -float('inf')], 0)
    
    return df



def transform_ga4_to_analytics_format(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transform GA4/Meta data structure to analytics overview format
    
    Args:
        df: Raw DataFrame from data_fetcher.get_all_data()
        
    Returns:
        Transformed DataFrame ready for analytics_overview.py
    """
    if df.empty:
        return pd.DataFrame()
    
    # Ensure required columns exist with defaults
    required_cols = {
        'source': '(not set)',
        'medium': '(not set)',
        'campaign_name': '(not set)',
        'sessions': 0,
        'users': 0,
        'pageviews': 0,
        'conversions': 0,
        'conversion_value': 0,
        'spend': 0,
        'clicks': 0,
        'impressions': 0
    }
    
    for col, default_val in required_cols.items():
        if col not in df.columns:
            df[col] = default_val
    
    # Categorize platform and type
    df['Plataforma'] = df.apply(
        lambda row: categorize_platform(row['source'], row['medium'], row.get('campaign_name', '')), 
        axis=1
    )
    df['Tipo'] = df.apply(
        lambda row: categorize_type(row['Plataforma'], row['medium']), 
        axis=1
    )
    
    # Create Fuente/Campaña column
    df['Fuente/Campaña'] = df.apply(
        lambda row: row.get('campaign_name', row['source']) if row.get('campaign_name') not in ['(not set)', '', None] else row['source'],
        axis=1
    )
    
    # Rename columns to match expected format BEFORE calculating metrics
    df = df.rename(columns={
        'sessions': 'Sesiones',
        'users': 'Usuarios',
        'pageviews': 'Pageviews',
        'conversions': 'Conversiones',
        'conversion_value': 'Ingresos (S/)',
        'spend': 'Inversión (S/)',
        'clicks': 'Clicks',
        'impressions': 'Impresiones'
    })
    
    # Calculate Nuevos Usuarios (approximate as 80% of users)
    df['Nuevos Usuarios'] = (df['Usuarios'] * 0.8).astype(int)
    
    # Calculate derived metrics (after renaming!)
    df = calculate_derived_metrics(df)
    
    # Select and order columns
    final_columns = [
        'Plataforma', 'Fuente/Campaña', 'Tipo', 'Sesiones', 'Usuarios', 
        'Nuevos Usuarios', 'Pageviews', 'Tasa Rebote %', 'Duración Promedio (seg)',
        'Conversiones', 'Tasa Conversión %', 'Inversión (S/)', 'Ingresos (S/)',
        'CPC (S/)', 'CPA (S/)', 'ROAS', 'Clicks', 'Impresiones'
    ]
    
    # Keep only columns that exist
    final_columns = [col for col in final_columns if col in df.columns]
    
    return df[final_columns]



def get_analytics_data(days: int = 30) -> pd.DataFrame:
    """
    Main function to get analytics data ready for visualization
    
    Args:
        days: Number of days to fetch data for
        
    Returns:
        Transformed DataFrame ready for analytics_overview.py
    """
    from app.dashboard import data_fetcher
    
    # Get combined data from GA4 and Meta
    raw_df = data_fetcher.get_all_data(days=days)
    
    if raw_df.empty:
        print("⚠️ No data available from GA4 or Meta Ads")
        return pd.DataFrame()
    
    # Transform to analytics format
    analytics_df = transform_ga4_to_analytics_format(raw_df)
    
    # Group by Plataforma and Fuente/Campaña to consolidate
    if not analytics_df.empty:
        analytics_df = analytics_df.groupby(['Plataforma', 'Fuente/Campaña', 'Tipo'], as_index=False).agg({
            'Sesiones': 'sum',
            'Usuarios': 'sum',
            'Nuevos Usuarios': 'sum',
            'Pageviews': 'sum',
            'Tasa Rebote %': 'mean',
            'Duración Promedio (seg)': 'mean',
            'Conversiones': 'sum',
            'Tasa Conversión %': 'mean',
            'Inversión (S/)': 'sum',
            'Ingresos (S/)': 'sum',
            'CPC (S/)': 'mean',
            'CPA (S/)': 'mean',
            'ROAS': 'mean',
            'Clicks': 'sum',
            'Impresiones': 'sum'
        })
    
    print(f"✅ Transformed {len(analytics_df)} analytics records")
    return analytics_df
