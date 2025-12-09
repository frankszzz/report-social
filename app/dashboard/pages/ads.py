import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from app.dashboard import data_fetcher

def show(hierarchy=None):
    st.markdown("### 🎨 Análisis de Anuncios - Datos Reales de Meta")

    # Obtener datos REALES de Meta Ads a nivel de anuncio
    df = data_fetcher.get_ads_data(days=7)

    if df.empty:
        st.warning("⚠️ No hay datos de anuncios disponibles. Verifica la conexión con Meta Ads.")
        return

    # Renombrar columnas para el display
    df = df.rename(columns={
        'ad_name': 'Ad Name',
        'campaign_name': 'Campaign',
        'adset_name': 'AdSet',
        'platform': 'Platform',
        'spend': 'Spend',
        'conversion_value': 'Revenue',
        'clicks': 'Clicks',
        'conversions': 'Conversions',
        'impressions': 'Impressions'
    })

    # Aplicar filtros de jerarquía
    if hierarchy:
        if hierarchy.get('platform') and hierarchy['platform'] != 'All':
            df = df[df['Platform'] == hierarchy['platform']]
        if hierarchy.get('campaign') and hierarchy['campaign'] != 'All':
            df = df[df['Campaign'] == hierarchy['campaign']]
        if hierarchy.get('adset') and hierarchy['adset'] != 'All':
            df = df[df['AdSet'] == hierarchy['adset']]
        if hierarchy.get('ad') and hierarchy['ad'] != 'All':
            df = df[df['Ad Name'] == hierarchy['ad']]

    if df.empty:
        st.warning("⚠️ No hay datos para los filtros seleccionados.")
        return

    # Calcular métricas derivadas (si no están ya calculadas)
    if 'CTR' not in df.columns:
        df['CTR'] = (df['Clicks'] / df['Impressions'] * 100).fillna(0)
    if 'CVR' not in df.columns:
        df['CVR'] = (df['Conversions'] / df['Clicks'] * 100).fillna(0)
    if 'CPC' not in df.columns:
        df['CPC'] = (df['Spend'] / df['Clicks']).fillna(0)
    if 'CPA' not in df.columns:
        df['CPA'] = (df['Spend'] / df['Conversions']).fillna(0)
    if 'ROAS' not in df.columns:
        df['ROAS'] = (df['Revenue'] / df['Spend']).fillna(0)

    # Métricas principales
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("👁️ Impresiones", f"{int(df['Impressions'].sum()):,}")
    with col2:
        st.metric("🖱️ Clicks", f"{int(df['Clicks'].sum()):,}", delta=f"CTR: {(df['Clicks'].sum()/df['Impressions'].sum()*100):.2f}%")
    with col3:
        st.metric("🎯 Conversiones", f"{int(df['Conversions'].sum()):,}", delta=f"CVR: {df['CVR'].mean():.2f}%")
    with col4:
        st.metric("💰 CPA Promedio", f"S/ {df['CPA'].mean():.2f}")

    st.markdown("---")

    # Gráficos
    col1, col2 = st.columns(2)

    with col1:
        # Top anuncios por conversiones
        df_top = df.nlargest(5, 'Conversions')
        fig_top = go.Figure()
        fig_top.add_trace(go.Bar(
            x=df_top['Conversions'],
            y=df_top['Ad Name'],
            orientation='h',
            marker_color='#10b981',
            text=df_top['Conversions'],
            textposition='outside'
        ))
        fig_top.update_layout(
            title="🏆 Top 5 Anuncios por Conversiones",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(title="Conversiones", gridcolor='#2d3139'),
            yaxis=dict(gridcolor='#2d3139'),
            height=400
        )
        st.plotly_chart(fig_top, use_container_width=True)

    with col2:
        # CTR vs CVR scatter
        fig_scatter = go.Figure()
        fig_scatter.add_trace(go.Scatter(
            x=df['CTR'],
            y=df['CVR'],
            mode='markers+text',
            marker=dict(
                size=df['Spend']/50,
                color=df['ROAS'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="ROAS")
            ),
            text=df['Ad Name'].str[:15],
            textposition="top center",
            textfont=dict(size=8, color='white')
        ))
        fig_scatter.update_layout(
            title="📊 CTR vs CVR (tamaño = inversión)",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(title="CTR (%)", gridcolor='#2d3139'),
            yaxis=dict(title="CVR (%)", gridcolor='#2d3139'),
            height=400
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    st.markdown("---")

    # Performance por plataforma
    col1, col2 = st.columns(2)

    with col1:
        platform_perf = df.groupby('Platform').agg({
            'Impressions': 'sum',
            'Clicks': 'sum',
            'Conversions': 'sum',
            'Spend': 'sum',
            'Revenue': 'sum'
        }).reset_index()
        platform_perf['CTR'] = (platform_perf['Clicks'] / platform_perf['Impressions'] * 100).round(2)
        platform_perf['ROAS'] = (platform_perf['Revenue'] / platform_perf['Spend']).round(2)

        fig_platform = go.Figure()
        fig_platform.add_trace(go.Bar(
            name='CTR',
            x=platform_perf['Platform'],
            y=platform_perf['CTR'],
            marker_color='#60a5fa',
            yaxis='y',
            text=platform_perf['CTR'],
            textposition='outside'
        ))
        fig_platform.add_trace(go.Scatter(
            name='ROAS',
            x=platform_perf['Platform'],
            y=platform_perf['ROAS'],
            marker_color='#f59e0b',
            yaxis='y2',
            mode='lines+markers+text',
            text=platform_perf['ROAS'],
            textposition='top center'
        ))
        fig_platform.update_layout(
            title="📈 CTR y ROAS por Plataforma",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(title="CTR (%)", gridcolor='#2d3139'),
            yaxis2=dict(title="ROAS", overlaying='y', side='right', gridcolor='#2d3139'),
            height=400,
            legend=dict(x=0.01, y=0.99)
        )
        st.plotly_chart(fig_platform, use_container_width=True)

    with col2:
        # CPA por anuncio
        df_cpa = df.nsmallest(5, 'CPA')
        fig_cpa = go.Figure()
        fig_cpa.add_trace(go.Bar(
            x=df_cpa['Ad Name'],
            y=df_cpa['CPA'],
            marker_color='#8b5cf6',
            text=df_cpa['CPA'].round(2),
            textposition='outside'
        ))
        fig_cpa.update_layout(
            title="💵 Mejor CPA (Top 5)",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(tickangle=-45, gridcolor='#2d3139'),
            yaxis=dict(title="CPA (S/)", gridcolor='#2d3139'),
            height=400
        )
        st.plotly_chart(fig_cpa, use_container_width=True)

    st.markdown("---")

    # Tabla detallada
    st.markdown("#### 📋 Detalle de Anuncios")

    # Selector de plataforma
    platform_filter = st.multiselect(
        "Filtrar por Plataforma",
        options=['Todos'] + list(df['Platform'].unique()),
        default=['Todos']
    )

    df_filtered = df if 'Todos' in platform_filter else df[df['Platform'].isin(platform_filter)]

    # Seleccionar columnas disponibles
    display_cols = ['Ad Name', 'Campaign', 'AdSet', 'Platform', 'Impressions', 'Clicks', 'CTR',
                    'CPC', 'Conversions', 'CVR', 'CPA', 'Spend', 'Revenue', 'ROAS']
    df_display = df_filtered[display_cols].copy()

    df_display['Impressions'] = df_display['Impressions'].apply(lambda x: f"{int(x):,}")
    df_display['Clicks'] = df_display['Clicks'].apply(lambda x: f"{int(x):,}")
    df_display['Conversions'] = df_display['Conversions'].apply(lambda x: f"{int(x):,}")
    df_display['CTR'] = df_display['CTR'].apply(lambda x: f"{x:.2f}%")
    df_display['CPC'] = df_display['CPC'].apply(lambda x: f"S/ {x:.2f}")
    df_display['CVR'] = df_display['CVR'].apply(lambda x: f"{x:.2f}%")
    df_display['CPA'] = df_display['CPA'].apply(lambda x: f"S/ {x:.2f}")
    df_display['Spend'] = df_display['Spend'].apply(lambda x: f"S/ {x:,.2f}")
    df_display['Revenue'] = df_display['Revenue'].apply(lambda x: f"S/ {x:,.2f}")
    df_display['ROAS'] = df_display['ROAS'].apply(lambda x: f"{x:.2f}")

    st.dataframe(df_display, use_container_width=True, height=400)
