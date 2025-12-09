import streamlit as st
import plotly.graph_objects as go
import pandas as pd

def show():
    st.markdown("## 🎯 Funil de Tráfego - Dados Reais")

    # Fetch real data
    try:
        from app.dashboard import analytics_data_transformer
        # Get data for last 30 days by default
        df = analytics_data_transformer.get_analytics_data(days=30)
        
        if df.empty:
            st.warning("⚠️ No hay datos disponibles para generar el funnel.")
            return

        # Calculate Funnel Metrics
        # Impressions: Sum of Impressions (Meta) + Pageviews (GA4 as proxy for top of funnel if no impressions)
        # Actually, let's keep it clean:
        # Impressions (Meta)
        # Clicks (Meta + GA4 Sessions)
        # Page Views (GA4)
        # Conversions (Purchases)
        
        total_impressions = df['Impresiones'].sum()
        total_clicks = df['Clicks'].sum()
        total_sessions = df['Sesiones'].sum() # Use sessions as a proxy for site visits/clicks if clicks missing
        total_pageviews = df['Pageviews'].sum()
        total_conversions = df['Conversiones'].sum()
        
        # If clicks are 0 but we have sessions, use sessions as clicks proxy for the funnel visualization
        # (Common in GA4 where 'clicks' might not be tracked directly for organic)
        display_clicks = total_clicks if total_clicks > 0 else total_sessions

        # Metrics Row
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("👁️ Impresiones", f"{int(total_impressions):,}")

        with col2:
            st.metric("🖱️ Clicks / Sesiones", f"{int(display_clicks):,}")

        with col3:
            st.metric("📄 Page Views", f"{int(total_pageviews):,}")

        with col4:
            st.metric("🛒 Conversiones", f"{int(total_conversions):,}")

        st.markdown("---")

        # Funnel Chart
        col_funnel, col_metrics = st.columns([2, 1])

        with col_funnel:
            stages = ['Impresiones', 'Clicks/Sesiones', 'Page Views', 'Conversiones']
            values = [total_impressions, display_clicks, total_pageviews, total_conversions]
            
            # Handle case where impressions might be 0 (e.g. only Organic traffic)
            # If Impressions < Clicks, it looks weird. Let's adjust or hide.
            if total_impressions < display_clicks:
                 # Fallback: Maybe don't show impressions or assume 100% from clicks?
                 # For now, let's just plot what we have, but maybe warn or adjust.
                 pass

            colors = ['#60a5fa', '#3b82f6', '#2563eb', '#1d4ed8']

            fig = go.Figure()

            fig.add_trace(go.Funnel(
                y=stages,
                x=values,
                textposition="inside",
                textinfo="value+percent initial",
                textfont=dict(size=16, color='white', family='Arial Black'),
                marker=dict(
                    color=colors,
                    line=dict(width=2, color='#1e293b')
                ),
                connector=dict(
                    line=dict(color='#3b82f6', width=3)
                )
            ))

            fig.update_layout(
                plot_bgcolor='#0e1117',
                paper_bgcolor='#0e1117',
                font=dict(color='white', size=14),
                height=500,
                margin=dict(l=20, r=20, t=40, b=20),
                title=dict(
                    text="Funnel de Conversión",
                    font=dict(size=20, color='white'),
                    x=0.5,
                    xanchor='center'
                )
            )

            st.plotly_chart(fig, use_container_width=True)

        with col_metrics:
            st.markdown("### 📊 Tasas de Conversión")
            
            # Calculate rates safely
            ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
            session_to_pv = (total_pageviews / display_clicks * 100) if display_clicks > 0 else 0
            # Note: Pageviews usually > Sessions, so this might be > 100%. 
            # Let's use Conversion Rate (Sessions -> Conversions)
            
            cv_rate = (total_conversions / display_clicks * 100) if display_clicks > 0 else 0
            
            st.metric("CTR (Impr -> Click)", f"{ctr:.2f}%")
            st.metric("Engagement (Click -> PV)", f"{session_to_pv:.2f}%")
            st.metric("Tasa de Conversión Global", f"{cv_rate:.2f}%")

            st.markdown("---")
            st.markdown("### 💰 Costos")
            
            total_spend = df['Inversión (S/)'].sum()
            cpa = total_spend / total_conversions if total_conversions > 0 else 0
            cpm = (total_spend / total_impressions * 1000) if total_impressions > 0 else 0
            
            st.metric("Costo por Conversión (CPA)", f"S/ {cpa:.2f}")
            st.metric("CPM", f"S/ {cpm:.2f}")

        # Evolution Chart (Daily)
        st.markdown("---")
        st.markdown("### 📈 Evolución Temporal (Últimos 30 días)")
        
        # We need daily data for this. 
        # analytics_data_transformer.get_analytics_data returns aggregated data by platform/campaign.
        # We need to fetch daily data again or refactor transformer to return daily.
        # For simplicity, let's re-fetch daily data using data_fetcher directly and aggregate by date.
        
        from app.dashboard import data_fetcher
        daily_df = data_fetcher.get_all_data(days=30)
        
        if not daily_df.empty:
            # Ensure date column is datetime
            if 'date' in daily_df.columns:
                daily_df['date'] = pd.to_datetime(daily_df['date'])
                
                # Group by date
                daily_agg = daily_df.groupby('date').agg({
                    'conversion_value': 'sum',
                    'conversions': 'sum'
                }).reset_index().sort_values('date')
                
                fig_line = go.Figure()

                fig_line.add_trace(go.Scatter(
                    x=daily_agg['date'],
                    y=daily_agg['conversion_value'],
                    mode='lines',
                    name='Ingresos',
                    line=dict(color='#10b981', width=3),
                    fill='tozeroy',
                    fillcolor='rgba(16, 185, 129, 0.1)'
                ))

                fig_line.add_trace(go.Scatter(
                    x=daily_agg['date'],
                    y=daily_agg['conversions'],
                    mode='lines',
                    name='Conversiones',
                    line=dict(color='#3b82f6', width=3),
                    yaxis='y2',
                    fill='tozeroy',
                    fillcolor='rgba(59, 130, 246, 0.1)'
                ))

                fig_line.update_layout(
                    plot_bgcolor='#0e1117',
                    paper_bgcolor='#0e1117',
                    font=dict(color='white'),
                    height=350,
                    margin=dict(l=20, r=20, t=20, b=20),
                    xaxis=dict(gridcolor='#1e293b', showgrid=True),
                    yaxis=dict(
                        title='Ingresos (S/)',
                        titlefont=dict(color='#10b981'),
                        tickfont=dict(color='#10b981'),
                        gridcolor='#1e293b'
                    ),
                    yaxis2=dict(
                        title='Conversiones',
                        titlefont=dict(color='#3b82f6'),
                        tickfont=dict(color='#3b82f6'),
                        overlaying='y',
                        side='right',
                        gridcolor='#1e293b'
                    ),
                    legend=dict(orientation='h', y=1.1),
                    hovermode='x unified'
                )
                st.plotly_chart(fig_line, use_container_width=True)
            else:
                 st.info("No se pudo generar el gráfico temporal (falta columna de fecha).")

    except Exception as e:
        st.error(f"❌ Error al cargar el funnel: {str(e)}")
        import traceback
        st.code(traceback.format_exc())

