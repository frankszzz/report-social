import streamlit as st
from app.dashboard import data_fetcher

def hierarchy_drilldown():
    """
    Component to filter by hierarchy (Platform -> Campaign -> AdSet -> Ad).
    Loads real data from Meta Ads API.
    """
    st.sidebar.subheader("Hierarchy Filter")

    # Obtener datos reales para poblar los filtros
    df_ads = data_fetcher.get_ads_data(days=7)

    # Platform filter
    if not df_ads.empty:
        platforms = ["All"] + sorted(df_ads['platform'].unique().tolist())
    else:
        platforms = ["All", "Meta"]

    platform = st.sidebar.selectbox(
        "Platform",
        platforms,
        key="platform_filter"
    )

    # Filter data based on platform selection
    if platform != "All" and not df_ads.empty:
        df_filtered = df_ads[df_ads['platform'] == platform]
    else:
        df_filtered = df_ads

    # Campaign filter - populated dynamically based on platform
    if not df_filtered.empty:
        campaigns = ["All"] + sorted(df_filtered['campaign_name'].unique().tolist())
    else:
        campaigns = ["All"]

    campaign = st.sidebar.selectbox(
        "Campaign",
        campaigns,
        key="campaign_filter"
    )

    # Filter further by campaign
    if campaign != "All" and not df_filtered.empty:
        df_filtered = df_filtered[df_filtered['campaign_name'] == campaign]

    # AdSet filter
    if not df_filtered.empty:
        adsets = ["All"] + sorted(df_filtered['adset_name'].unique().tolist())
    else:
        adsets = ["All"]

    adset = st.sidebar.selectbox(
        "AdSet / AdGroup",
        adsets,
        key="adset_filter"
    )

    # Filter further by adset
    if adset != "All" and not df_filtered.empty:
        df_filtered = df_filtered[df_filtered['adset_name'] == adset]

    # Ad filter
    if not df_filtered.empty:
        ads = ["All"] + sorted(df_filtered['ad_name'].unique().tolist())
    else:
        ads = ["All"]

    ad = st.sidebar.selectbox(
        "Ad",
        ads,
        key="ad_filter"
    )

    return {
        "platform": platform,
        "campaign": campaign,
        "adset": adset,
        "ad": ad
    }
