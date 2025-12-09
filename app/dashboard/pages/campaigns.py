import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from app.dashboard import data_fetcher

def show(hierarchy=None):
    st.markdown("### 📱 Análisis de Campañas - Datos Reales de Meta")

    # Obtener datos REALES de Meta Ads
    df = data_fetcher.get_campaigns_data(days=7)

    if df.empty:
        st.warning("⚠️ No hay datos disponibles. Verifica la conexión con Meta Ads.")
        return

    # Renombrar columnas para el display
    df = df.rename(columns={
        'campaign_name': 'Campaign',
        'platform': 'Platform',
        'spend': 'Spend',
        'conversion_value': 'Revenue',
        'clicks': 'Clicks',
        'conversions': 'Conversions'
    })

    # Aplicar filtros de jerarquía
    if hierarchy:
        if hierarchy.get('platform') and hierarchy['platform'] != 'All':
            df = df[df['Platform'] == hierarchy['platform']]
        if hierarchy.get('campaign') and hierarchy['campaign'] != 'All':
            df = df[df['Campaign'] == hierarchy['campaign']]

    if df.empty:
        st.warning("⚠️ No hay datos para los filtros seleccionados.")
        return

    # Calcular métricas adicionales
    df['ROAS'] = (df['Revenue'] / df['Spend']).fillna(0)
    df['CPA'] = (df['Spend'] / df['Conversions']).fillna(0)

    # Asegurarnos de que CTR existe (viene de data_fetcher pero verificamos)
    if 'CTR' not in df.columns:
        df['CTR'] = ((df['Clicks'] / df.get('impressions', df['Clicks'] * 100)) * 100).fillna(0)

    # Métricas principales
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💰 Inversión Total", f"S/ {df['Spend'].sum():,.2f}", delta=f"{len(df)} campañas")
    with col2:
        st.metric("💵 Facturación Total", f"S/ {df['Revenue'].sum():,.2f}")
    with col3:
        st.metric("📊 ROAS Promedio", f"{df['ROAS'].mean():.2f}")
    with col4:
        st.metric("🎯 Conversiones", f"{int(df['Conversions'].sum()):,}")

    st.markdown("---")

    # Gráficos en dos columnas
    col1, col2 = st.columns(2)

    with col1:
        # ROAS por campaña
        fig_roas = go.Figure()
        colors = ['#60a5fa' if x >= 3 else '#ef4444' for x in df['ROAS']]
        fig_roas.add_trace(go.Bar(
            x=df['Campaign'],
            y=df['ROAS'],
            marker_color=colors,
            text=df['ROAS'].round(2),
            textposition='outside',
            textfont=dict(color='white', size=12)
        ))
        fig_roas.update_layout(
            title="📊 ROAS por Campaña",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(tickangle=-45, gridcolor='#2d3139'),
            yaxis=dict(title="ROAS", gridcolor='#2d3139'),
            height=400
        )
        st.plotly_chart(fig_roas, use_container_width=True)

    with col2:
        # Inversión vs Facturación
        fig_comp = go.Figure()
        fig_comp.add_trace(go.Bar(
            name='Inversión',
            x=df['Campaign'],
            y=df['Spend'],
            marker_color='#f59e0b',
            text=df['Spend'].round(2),
            textposition='outside'
        ))
        fig_comp.add_trace(go.Bar(
            name='Facturación',
            x=df['Campaign'],
            y=df['Revenue'],
            marker_color='#10b981',
            text=df['Revenue'].round(2),
            textposition='outside'
        ))
        fig_comp.update_layout(
            title="💰 Inversión vs Facturación",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(tickangle=-45, gridcolor='#2d3139'),
            yaxis=dict(title="S/", gridcolor='#2d3139'),
            barmode='group',
            height=400
        )
        st.plotly_chart(fig_comp, use_container_width=True)

    st.markdown("---")

    # Performance por plataforma
    col1, col2 = st.columns(2)

    with col1:
        platform_data = df.groupby('Platform').agg({
            'Spend': 'sum',
            'Revenue': 'sum',
            'Conversions': 'sum'
        }).reset_index()
        platform_data['ROAS'] = platform_data['Revenue'] / platform_data['Spend']

        fig_platform = px.pie(
            platform_data,
            values='Spend',
            names='Platform',
            title='📈 Distribución de Inversión por Plataforma',
            color_discrete_sequence=['#60a5fa', '#f59e0b', '#10b981']
        )
        fig_platform.update_layout(
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            height=400
        )
        fig_platform.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_platform, use_container_width=True)

    with col2:
        # Tabla de performance por plataforma
        st.markdown("#### 🎯 Performance por Plataforma")
        platform_styled = platform_data.style.format({
            'Spend': 'S/ {:,.2f}',
            'Revenue': 'S/ {:,.2f}',
            'Conversions': '{:,}',
            'ROAS': '{:.2f}'
        })
        st.dataframe(platform_styled, use_container_width=True, height=350)

    st.markdown("---")

    # Tabla detallada de campañas
    st.markdown("#### 📋 Detalle de Campañas")
    df_display = df[['Campaign', 'Platform', 'Spend', 'Revenue', 'Clicks', 'Conversions', 'CTR', 'CPA', 'ROAS']].copy()
    df_display['Spend'] = df_display['Spend'].apply(lambda x: f"S/ {x:,.2f}")
    df_display['Revenue'] = df_display['Revenue'].apply(lambda x: f"S/ {x:,.2f}")
    df_display['CTR'] = df_display['CTR'].apply(lambda x: f"{x:.2f}%")
    df_display['CPA'] = df_display['CPA'].apply(lambda x: f"S/ {x:,.2f}")
    df_display['ROAS'] = df_display['ROAS'].apply(lambda x: f"{x:.2f}")
    df_display['Conversions'] = df_display['Conversions'].apply(lambda x: f"{int(x):,}")
    df_display['Clicks'] = df_display['Clicks'].apply(lambda x: f"{int(x):,}")
    st.dataframe(df_display, use_container_width=True, height=300)
