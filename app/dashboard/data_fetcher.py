"""
Helper para obtener datos reales de Meta Ads y Google Analytics
"""
import os
import asyncio
from datetime import datetime, timedelta, date
import pandas as pd
import streamlit as st


@st.cache_data(ttl=300)  # Cache por 5 minutos
def get_meta_data(days=7):
    """Obtiene datos reales de Meta Ads para los últimos N días"""
    try:
        # Importar el fetcher de Meta
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from app.etl.meta_ads import MetaAdsFetcher

        # Crear fechas
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)

        # Obtener datos
        fetcher = MetaAdsFetcher()

        # Ejecutar async
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        df = loop.run_until_complete(fetcher.fetch_daily_metrics(start_date, end_date))
        loop.close()

        return df
    except Exception as e:
        print(f"Error obteniendo datos de Meta: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_ga4_data(days=7):
    """Obtiene datos reales de Google Analytics 4 para los últimos N días"""
    try:
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from app.etl.ga4_fetcher import GA4Fetcher

        # Crear fechas
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)

        # Obtener datos
        fetcher = GA4Fetcher()

        # Ejecutar async
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        df = loop.run_until_complete(fetcher.fetch_daily_metrics(start_date, end_date))
        loop.close()

        return df
    except Exception as e:
        print(f"Error obteniendo datos de GA4: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_all_data(days=7):
    """Obtiene datos combinados de Meta Ads y Google Analytics"""
    meta_df = get_meta_data(days)
    ga4_df = get_ga4_data(days)

    # Combinar ambos dataframes
    if not meta_df.empty and not ga4_df.empty:
        combined_df = pd.concat([meta_df, ga4_df], ignore_index=True)
    elif not meta_df.empty:
        combined_df = meta_df
    elif not ga4_df.empty:
        combined_df = ga4_df
    else:
        combined_df = pd.DataFrame()

    return combined_df


@st.cache_data(ttl=300)
def get_meta_summary(days=7):
    """Obtiene resumen de métricas combinando Meta Ads y Google Analytics"""
    # Obtener datos de ambas fuentes
    meta_df = get_meta_data(days)
    ga4_df = get_ga4_data(days)

    # Inicializar totales
    total_spend = 0
    total_revenue = 0
    total_impressions = 0
    total_clicks = 0
    total_conversions = 0

    # Sumar datos de Meta
    if not meta_df.empty:
        total_spend += meta_df['spend'].sum()
        total_revenue += meta_df['conversion_value'].sum()
        total_impressions += meta_df['impressions'].sum()
        total_clicks += meta_df['clicks'].sum()
        total_conversions += meta_df['conversions'].sum()

    # Sumar datos de GA4
    if not ga4_df.empty:
        total_spend += ga4_df.get('spend', pd.Series([0])).sum()
        total_revenue += ga4_df['conversion_value'].sum()
        total_impressions += ga4_df.get('impressions', pd.Series([0])).sum()
        total_clicks += ga4_df['clicks'].sum()
        total_conversions += ga4_df['conversions'].sum()

    return {
        'spend': total_spend,
        'revenue': total_revenue,
        'impressions': total_impressions,
        'clicks': total_clicks,
        'conversions': total_conversions,
        'roas': total_revenue / total_spend if total_spend > 0 else 0,
        'ctr': (total_clicks / total_impressions * 100) if total_impressions > 0 else 0,
        'cpa': total_spend / total_conversions if total_conversions > 0 else 0
    }


@st.cache_data(ttl=300)
def get_campaigns_data(days=7):
    """Obtiene datos de campañas combinando Meta Ads y Google Analytics"""
    df = get_all_data(days)

    if df.empty:
        return pd.DataFrame()

    # Para GA4, crear IDs únicos basados en nombre de campaña
    if 'campaign_id' not in df.columns:
        df['campaign_id'] = 'ga4_' + df['campaign_name'].astype(str)

    # Asegurar que las columnas necesarias existen
    required_cols = ['impressions', 'clicks', 'spend', 'conversions', 'conversion_value']
    for col in required_cols:
        if col not in df.columns:
            df[col] = 0

    # Agrupar por campaña
    campaigns = df.groupby(['campaign_id', 'campaign_name', 'platform']).agg({
        'impressions': 'sum',
        'clicks': 'sum',
        'spend': 'sum',
        'conversions': 'sum',
        'conversion_value': 'sum'
    }).reset_index()

    # Calcular métricas
    campaigns['CTR'] = (campaigns['clicks'] / campaigns['impressions'] * 100).fillna(0).replace([float('inf'), -float('inf')], 0)
    campaigns['ROAS'] = (campaigns['conversion_value'] / campaigns['spend']).fillna(0).replace([float('inf'), -float('inf')], 0)
    campaigns['CPA'] = (campaigns['spend'] / campaigns['conversions']).fillna(0).replace([float('inf'), -float('inf')], 0)

    return campaigns


@st.cache_data(ttl=300)
def get_ads_data(days=7):
    """Obtiene datos de anuncios combinando Meta Ads y Google Analytics"""
    try:
        df = get_all_data(days)

        if df.empty:
            return pd.DataFrame()

        # Para datos que no tengan ad_id, crear uno basado en ad_name
        if 'ad_id' not in df.columns or df['ad_id'].isna().all():
            df['ad_id'] = df['platform'].astype(str) + '_' + df.get('ad_name', 'unknown').astype(str)

        # Asegurar que todas las columnas necesarias existen
        required_cols = ['ad_name', 'campaign_name', 'adset_name', 'platform',
                        'impressions', 'clicks', 'spend', 'conversions', 'conversion_value']
        for col in required_cols:
            if col not in df.columns:
                if col in ['impressions', 'clicks', 'spend', 'conversions', 'conversion_value']:
                    df[col] = 0
                else:
                    df[col] = 'N/A'

        # Agrupar por anuncio para consolidar
        df_grouped = df.groupby(['ad_id', 'ad_name', 'adset_name', 'campaign_name', 'platform']).agg({
            'impressions': 'sum',
            'clicks': 'sum',
            'spend': 'sum',
            'conversions': 'sum',
            'conversion_value': 'sum'
        }).reset_index()

        # Calcular métricas
        df_grouped['CTR'] = (df_grouped['clicks'] / df_grouped['impressions'] * 100).fillna(0).replace([float('inf'), -float('inf')], 0)
        df_grouped['CVR'] = (df_grouped['conversions'] / df_grouped['clicks'] * 100).fillna(0).replace([float('inf'), -float('inf')], 0)
        df_grouped['CPC'] = (df_grouped['spend'] / df_grouped['clicks']).fillna(0).replace([float('inf'), -float('inf')], 0)
        df_grouped['CPA'] = (df_grouped['spend'] / df_grouped['conversions']).fillna(0).replace([float('inf'), -float('inf')], 0)
        df_grouped['ROAS'] = (df_grouped['conversion_value'] / df_grouped['spend']).fillna(0).replace([float('inf'), -float('inf')], 0)

        return df_grouped
    except Exception as e:
        print(f"Error obteniendo datos de anuncios: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()


def format_currency(value):
    """Formatea números como Soles peruanos"""
    return f"S/ {value:,.2f}"


def format_number(value):
    """Formatea números con separadores de miles"""
    return f"{int(value):,}"


def format_percentage(value):
    """Formatea números como porcentaje"""
    return f"{value:.2f}%"
