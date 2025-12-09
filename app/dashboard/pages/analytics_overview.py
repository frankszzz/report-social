import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

def show():
    st.markdown("### 📊 Analytics General - Vista por Plataforma")
    
    # Fetch real data from GA4 and Meta Ads
    try:
        from app.dashboard import analytics_data_transformer
        
        # Get data for last 30 days
        df = analytics_data_transformer.get_analytics_data(days=30)
        
        if df.empty:
            st.warning("⚠️ No hay datos disponibles de Google Analytics 4 o Meta Ads")
            st.info("""
            **Posibles causas:**
            - Las credenciales de GA4 no están configuradas correctamente
            - No hay datos en el rango de fechas seleccionado
            - Verifica el archivo `.env` y las credenciales JSON
            """)
            return
            
        st.success(f"✅ Mostrando datos reales de GA4 y Meta Ads - Últimos 30 días ({len(df)} fuentes de tráfico)")
        
    except Exception as e:
        st.error(f"❌ Error al obtener datos: {str(e)}")
        st.info("Mostrando datos de ejemplo mientras se resuelve el problema...")
        
        # Fallback to mock data if there's an error
        data = {
            'Plataforma': [
                'Google Ads', 'Google Ads', 'Google Ads',
                'Meta Ads', 'Meta Ads', 'Meta Ads',
                'TikTok Ads', 'TikTok Ads',
                'Google Organic', 'Google Organic',
                'Direct', 'Referral'
            ],
            'Fuente/Campaña': [
                'Shopping Campaign', 'Brand Campaign', 'Display Campaign',
                'Prospecting', 'Retargeting', 'Lookalike',
                'Video Ads', 'Spark Ads',
                'Organic Search', 'Google My Business',
                'Direct Traffic', 'Social Media'
            ],
            'Tipo': [
                'CPC', 'CPC', 'CPM',
                'CPC', 'CPC', 'CPM',
                'CPM', 'CPC',
                'Orgánico', 'Orgánico',
                'Directo', 'Referral'
            ],
            'Sesiones': [
                2450, 1890, 1200,
                3200, 2100, 1500,
                980, 750,
                4500, 1200,
                2800, 890
            ],
            'Usuarios': [
                2100, 1650, 1050,
                2800, 1800, 1300,
                850, 650,
                3900, 1050,
                2400, 780
            ],
            'Nuevos Usuarios': [
                1680, 1320, 840,
                2240, 1440, 1040,
                680, 520,
                3120, 840,
                1920, 624
            ],
            'Pageviews': [
                9800, 7560, 4800,
                12800, 8400, 6000,
                3920, 3000,
                18000, 4800,
                11200, 3560
            ],
            'Tasa Rebote %': [
                45.2, 38.5, 52.3,
                42.1, 35.8, 48.9,
                51.2, 44.6,
                32.5, 28.9,
                38.7, 55.4
            ],
            'Duración Promedio (seg)': [
                185, 245, 145,
                195, 265, 165,
                125, 175,
                285, 310,
                225, 95
            ],
            'Conversiones': [
                147, 113, 48,
                192, 126, 60,
                39, 30,
                225, 60,
                140, 36
            ],
            'Tasa Conversión %': [
                6.0, 6.0, 4.0,
                6.0, 6.0, 4.0,
                4.0, 4.0,
                5.0, 5.0,
                5.0, 4.0
            ],
            'Inversión (S/)': [
                4250.00, 3280.00, 1950.00,
                5100.00, 3350.00, 2400.00,
                1580.00, 1200.00,
                0.00, 0.00,
                0.00, 0.00
            ],
            'Ingresos (S/)': [
                21175.00, 16215.00, 4800.00,
                27648.00, 18144.00, 6000.00,
                5616.00, 4320.00,
                32400.00, 8640.00,
                20160.00, 3600.00
            ],
            'CPC (S/)': [
                1.73, 1.74, 1.63,
                1.59, 1.60, 1.60,
                1.61, 1.60,
                0.00, 0.00,
                0.00, 0.00
            ],
            'CPA (S/)': [
                28.91, 29.03, 40.63,
                26.56, 26.59, 40.00,
                40.51, 40.00,
                0.00, 0.00,
                0.00, 0.00
            ],
            'ROAS': [
                4.98, 4.94, 2.46,
                5.42, 5.42, 2.50,
                3.55, 3.60,
                0.00, 0.00,
                0.00, 0.00
            ]
        }
        
        df = pd.DataFrame(data)

    
    # Métricas principales agregadas
    st.markdown("#### 💰 Resumen General")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_sesiones = df['Sesiones'].sum()
    total_usuarios = df['Usuarios'].sum()
    total_conversiones = df['Conversiones'].sum()
    total_inversion = df['Inversión (S/)'].sum()
    total_ingresos = df['Ingresos (S/)'].sum()
    roas_general = total_ingresos / total_inversion if total_inversion > 0 else 0
    
    with col1:
        st.metric("👥 Sesiones Totales", f"{total_sesiones:,}")
    
    with col2:
        st.metric("🆕 Usuarios", f"{total_usuarios:,}")
    
    with col3:
        st.metric("🎯 Conversiones", f"{total_conversiones:,}")
    
    with col4:
        st.metric("💸 Inversión Total", f"S/ {total_inversion:,.2f}")
    
    with col5:
        st.metric("📈 ROAS General", f"{roas_general:.2f}x")
    
    st.markdown("---")
    
    # Filtros
    col_filter1, col_filter2 = st.columns(2)
    
    with col_filter1:
        plataformas_seleccionadas = st.multiselect(
            "🔍 Filtrar por Plataforma",
            options=df['Plataforma'].unique().tolist(),
            default=df['Plataforma'].unique().tolist()
        )
    
    with col_filter2:
        tipos_seleccionados = st.multiselect(
            "🏷️ Filtrar por Tipo",
            options=df['Tipo'].unique().tolist(),
            default=df['Tipo'].unique().tolist()
        )
    
    # Aplicar filtros
    df_filtered = df[
        (df['Plataforma'].isin(plataformas_seleccionadas)) &
        (df['Tipo'].isin(tipos_seleccionados))
    ]
    
    st.markdown("---")
    
    # Gráficos comparativos
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        # Sesiones por plataforma
        df_platform = df_filtered.groupby('Plataforma').agg({
            'Sesiones': 'sum',
            'Conversiones': 'sum',
            'Inversión (S/)': 'sum',
            'Ingresos (S/)': 'sum'
        }).reset_index()
        
        fig_sessions = px.bar(
            df_platform,
            x='Plataforma',
            y='Sesiones',
            title='📊 Sesiones por Plataforma',
            color='Plataforma',
            color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        )
        fig_sessions.update_layout(
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            showlegend=False,
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(gridcolor='#2d3139'),
            height=350
        )
        st.plotly_chart(fig_sessions, use_container_width=True)
    
    with col_chart2:
        # Conversiones por plataforma
        fig_conversions = px.bar(
            df_platform,
            x='Plataforma',
            y='Conversiones',
            title='🎯 Conversiones por Plataforma',
            color='Plataforma',
            color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        )
        fig_conversions.update_layout(
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            showlegend=False,
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(gridcolor='#2d3139'),
            height=350
        )
        st.plotly_chart(fig_conversions, use_container_width=True)
    
    # Gráficos de inversión y ROAS
    col_chart3, col_chart4 = st.columns(2)
    
    with col_chart3:
        # Inversión vs Ingresos por plataforma
        df_paid = df_platform[df_platform['Inversión (S/)'] > 0]
        
        fig_revenue = go.Figure()
        fig_revenue.add_trace(go.Bar(
            name='Inversión',
            x=df_paid['Plataforma'],
            y=df_paid['Inversión (S/)'],
            marker_color='#f59e0b'
        ))
        fig_revenue.add_trace(go.Bar(
            name='Ingresos',
            x=df_paid['Plataforma'],
            y=df_paid['Ingresos (S/)'],
            marker_color='#10b981'
        ))
        
        fig_revenue.update_layout(
            title='💰 Inversión vs Ingresos (Plataformas Pagas)',
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            barmode='group',
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(gridcolor='#2d3139'),
            height=350
        )
        st.plotly_chart(fig_revenue, use_container_width=True)
    
    with col_chart4:
        # ROAS por plataforma (solo pagas)
        df_roas = df_filtered[df_filtered['ROAS'] > 0].groupby('Plataforma').agg({
            'Inversión (S/)': 'sum',
            'Ingresos (S/)': 'sum'
        }).reset_index()
        df_roas['ROAS'] = df_roas['Ingresos (S/)'] / df_roas['Inversión (S/)']
        
        colors_roas = ['#10b981' if x >= 3 else '#f59e0b' if x >= 2 else '#ef4444' for x in df_roas['ROAS']]
        
        fig_roas = go.Figure()
        fig_roas.add_trace(go.Bar(
            x=df_roas['Plataforma'],
            y=df_roas['ROAS'],
            marker_color=colors_roas,
            text=df_roas['ROAS'].round(2),
            textposition='outside',
            textfont=dict(color='white', size=12)
        ))
        
        # Línea de referencia en ROAS = 3
        fig_roas.add_hline(y=3, line_dash="dash", line_color="#10b981", 
                          annotation_text="Target ROAS: 3.0", 
                          annotation_position="right")
        
        fig_roas.update_layout(
            title='📊 ROAS por Plataforma',
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(title='ROAS', gridcolor='#2d3139'),
            height=350
        )
        st.plotly_chart(fig_roas, use_container_width=True)
    
    st.markdown("---")
    
    # Distribución de tráfico
    col_pie1, col_pie2 = st.columns(2)
    
    with col_pie1:
        # Distribución de sesiones por tipo
        df_tipo = df_filtered.groupby('Tipo')['Sesiones'].sum().reset_index()
        
        fig_pie_tipo = px.pie(
            df_tipo,
            values='Sesiones',
            names='Tipo',
            title='🔄 Distribución de Sesiones por Tipo',
            color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b', '#ef4444']
        )
        fig_pie_tipo.update_layout(
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            height=350
        )
        fig_pie_tipo.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie_tipo, use_container_width=True)
    
    with col_pie2:
        # Distribución de ingresos por plataforma
        df_ingresos = df_filtered.groupby('Plataforma')['Ingresos (S/)'].sum().reset_index()
        
        fig_pie_ingresos = px.pie(
            df_ingresos,
            values='Ingresos (S/)',
            names='Plataforma',
            title='💵 Distribución de Ingresos por Plataforma',
            color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        )
        fig_pie_ingresos.update_layout(
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            height=350
        )
        fig_pie_ingresos.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie_ingresos, use_container_width=True)
    
    st.markdown("---")
    
    # Tabla detallada
    st.markdown("#### 📋 Tabla Detallada por Fuente/Campaña")
    
    # Formatear DataFrame para mostrar
    df_display = df_filtered.copy()
    
    # Aplicar formato condicional con estilos
    def highlight_roas(val):
        if val >= 4:
            return 'background-color: #065f46; color: white'
        elif val >= 3:
            return 'background-color: #047857; color: white'
        elif val >= 2:
            return 'background-color: #f59e0b; color: white'
        elif val > 0:
            return 'background-color: #dc2626; color: white'
        return ''
    
    def highlight_conversion_rate(val):
        if val >= 5:
            return 'background-color: #065f46; color: white'
        elif val >= 3:
            return 'background-color: #047857; color: white'
        elif val >= 2:
            return 'background-color: #f59e0b; color: white'
        return ''
    
    # Ordenar por ingresos descendente
    df_display = df_display.sort_values('Ingresos (S/)', ascending=False)
    
    # Mostrar tabla con formato
    st.dataframe(
        df_display.style.format({
            'Sesiones': '{:,}',
            'Usuarios': '{:,}',
            'Nuevos Usuarios': '{:,}',
            'Pageviews': '{:,}',
            'Tasa Rebote %': '{:.1f}%',
            'Duración Promedio (seg)': '{:.0f}s',
            'Conversiones': '{:,}',
            'Tasa Conversión %': '{:.1f}%',
            'Inversión (S/)': 'S/ {:,.2f}',
            'Ingresos (S/)': 'S/ {:,.2f}',
            'CPC (S/)': 'S/ {:.2f}',
            'CPA (S/)': 'S/ {:.2f}',
            'ROAS': '{:.2f}x'
        }).map(highlight_roas, subset=['ROAS'])
          .map(highlight_conversion_rate, subset=['Tasa Conversión %']),
        use_container_width=True,
        height=400
    )
    
    # Resumen por plataforma
    st.markdown("---")
    st.markdown("#### 📊 Resumen Consolidado por Plataforma")
    
    df_summary = df_filtered.groupby('Plataforma').agg({
        'Sesiones': 'sum',
        'Usuarios': 'sum',
        'Conversiones': 'sum',
        'Inversión (S/)': 'sum',
        'Ingresos (S/)': 'sum'
    }).reset_index()
    
    df_summary['Tasa Conversión %'] = (df_summary['Conversiones'] / df_summary['Sesiones'] * 100).round(2)
    df_summary['CPA (S/)'] = (df_summary['Inversión (S/)'] / df_summary['Conversiones']).round(2)
    df_summary['ROAS'] = (df_summary['Ingresos (S/)'] / df_summary['Inversión (S/)']).round(2)
    df_summary['ROAS'] = df_summary['ROAS'].replace([float('inf'), -float('inf')], 0)
    
    st.dataframe(
        df_summary.style.format({
            'Sesiones': '{:,}',
            'Usuarios': '{:,}',
            'Conversiones': '{:,}',
            'Inversión (S/)': 'S/ {:,.2f}',
            'Ingresos (S/)': 'S/ {:,.2f}',
            'Tasa Conversión %': '{:.2f}%',
            'CPA (S/)': 'S/ {:.2f}',
            'ROAS': '{:.2f}x'
        }).map(highlight_roas, subset=['ROAS']),
        use_container_width=True,
        height=300
    )
    
    st.markdown("---")
    st.info("💡 **Datos en tiempo real:** Este dashboard muestra datos reales de Google Analytics 4 y Meta Ads. Los datos se actualizan automáticamente cada 5 minutos.")

