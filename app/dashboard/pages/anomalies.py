import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

def show():
    st.markdown("### ⚠️ Detección de Anomalías")

    # Crear datos simulados para series temporales
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')

    # Simular datos de ROAS con anomalía
    roas_normal = np.random.normal(3.5, 0.3, 30)
    roas_normal[25] = 2.2  # Anomalía - caída brusca
    roas_normal[26] = 2.5  # Recuperación parcial

    # Simular datos de CPA con anomalía
    cpa_normal = np.random.normal(15, 1.5, 30)
    cpa_normal[27] = 22  # Anomalía - aumento brusco
    cpa_normal[28] = 19  # Sigue alto

    # Crear DataFrame
    df = pd.DataFrame({
        'Fecha': dates,
        'ROAS': roas_normal,
        'CPA': cpa_normal,
        'Conversiones': np.random.randint(80, 150, 30),
        'Gasto': np.random.uniform(1000, 2000, 30)
    })

    # Alertas activas
    st.markdown("#### 🚨 Alertas Activas")

    col1, col2 = st.columns(2)

    with col1:
        st.error("""
        **⚠️ ROAS Crítico - TikTok**

        - **Métrica:** ROAS
        - **Plataforma:** TikTok
        - **Caída:** -37.1% vs promedio 30 días
        - **Valor actual:** 2.20
        - **Valor esperado:** 3.50
        - **Detectado:** Hace 5 días

        **Acción sugerida:** Revisar creativos y segmentación de audiencia
        """)

    with col2:
        st.warning("""
        **⚡ CPA Elevado - Google Shopping**

        - **Métrica:** CPA
        - **Plataforma:** Google Shopping
        - **Aumento:** +46.7% vs promedio 30 días
        - **Valor actual:** S/ 22.00
        - **Valor esperado:** S/ 15.00
        - **Detectado:** Hace 3 días

        **Acción sugerida:** Optimizar pujas y keywords
        """)

    st.markdown("---")

    # Gráficos de series temporales
    col1, col2 = st.columns(2)

    with col1:
        # Gráfico de ROAS con límites de control
        mean_roas = df['ROAS'].mean()
        std_roas = df['ROAS'].std()

        fig_roas = go.Figure()

        # Banda de control (±2 desviaciones estándar)
        fig_roas.add_trace(go.Scatter(
            x=df['Fecha'],
            y=[mean_roas + 2*std_roas] * len(df),
            name='Límite Superior',
            line=dict(color='rgba(100, 200, 100, 0.3)', dash='dash'),
            showlegend=True
        ))

        fig_roas.add_trace(go.Scatter(
            x=df['Fecha'],
            y=[mean_roas - 2*std_roas] * len(df),
            name='Límite Inferior',
            line=dict(color='rgba(200, 100, 100, 0.3)', dash='dash'),
            fill='tonexty',
            fillcolor='rgba(150, 150, 150, 0.1)',
            showlegend=True
        ))

        # Línea promedio
        fig_roas.add_trace(go.Scatter(
            x=df['Fecha'],
            y=[mean_roas] * len(df),
            name='Promedio',
            line=dict(color='#60a5fa', dash='dot'),
            showlegend=True
        ))

        # Datos reales
        colors = ['#ef4444' if (x < mean_roas - 2*std_roas or x > mean_roas + 2*std_roas) else '#10b981'
                  for x in df['ROAS']]

        fig_roas.add_trace(go.Scatter(
            x=df['Fecha'],
            y=df['ROAS'],
            name='ROAS Real',
            mode='lines+markers',
            line=dict(color='white', width=2),
            marker=dict(size=8, color=colors),
            showlegend=True
        ))

        fig_roas.update_layout(
            title="📉 ROAS - Últimos 30 días (TikTok)",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(title="ROAS", gridcolor='#2d3139'),
            height=400,
            legend=dict(x=0.01, y=0.99)
        )

        st.plotly_chart(fig_roas, use_container_width=True)

    with col2:
        # Gráfico de CPA con límites de control
        mean_cpa = df['CPA'].mean()
        std_cpa = df['CPA'].std()

        fig_cpa = go.Figure()

        # Banda de control
        fig_cpa.add_trace(go.Scatter(
            x=df['Fecha'],
            y=[mean_cpa + 2*std_cpa] * len(df),
            name='Límite Superior',
            line=dict(color='rgba(200, 100, 100, 0.3)', dash='dash'),
            showlegend=True
        ))

        fig_cpa.add_trace(go.Scatter(
            x=df['Fecha'],
            y=[mean_cpa - 2*std_cpa] * len(df),
            name='Límite Inferior',
            line=dict(color='rgba(100, 200, 100, 0.3)', dash='dash'),
            fill='tonexty',
            fillcolor='rgba(150, 150, 150, 0.1)',
            showlegend=True
        ))

        # Línea promedio
        fig_cpa.add_trace(go.Scatter(
            x=df['Fecha'],
            y=[mean_cpa] * len(df),
            name='Promedio',
            line=dict(color='#f59e0b', dash='dot'),
            showlegend=True
        ))

        # Datos reales
        colors_cpa = ['#ef4444' if (x < mean_cpa - 2*std_cpa or x > mean_cpa + 2*std_cpa) else '#10b981'
                      for x in df['CPA']]

        fig_cpa.add_trace(go.Scatter(
            x=df['Fecha'],
            y=df['CPA'],
            name='CPA Real',
            mode='lines+markers',
            line=dict(color='white', width=2),
            marker=dict(size=8, color=colors_cpa),
            showlegend=True
        ))

        fig_cpa.update_layout(
            title="📈 CPA - Últimos 30 días (Google Shopping)",
            plot_bgcolor='#0e1117',
            paper_bgcolor='#0e1117',
            font=dict(color='white'),
            xaxis=dict(gridcolor='#2d3139'),
            yaxis=dict(title="CPA (S/)", gridcolor='#2d3139'),
            height=400,
            legend=dict(x=0.01, y=0.99)
        )

        st.plotly_chart(fig_cpa, use_container_width=True)

    st.markdown("---")

    # Tabla de histórico de anomalías
    st.markdown("#### 📋 Histórico de Anomalías (Últimos 30 días)")

    anomalies_data = {
        'Fecha': [
            (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'),
            (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'),
            (datetime.now() - timedelta(days=12)).strftime('%Y-%m-%d'),
            (datetime.now() - timedelta(days=18)).strftime('%Y-%m-%d'),
            (datetime.now() - timedelta(days=25)).strftime('%Y-%m-%d')
        ],
        'Plataforma': ['TikTok', 'Google Shopping', 'Meta', 'Google', 'TikTok'],
        'Métrica': ['ROAS', 'CPA', 'CTR', 'Conversiones', 'CPC'],
        'Tipo': ['Caída Crítica', 'Aumento Alto', 'Caída Moderada', 'Caída Crítica', 'Aumento Moderado'],
        'Valor Detectado': ['2.20', 'S/ 22.00', '1.2%', '45', 'S/ 0.95'],
        'Valor Esperado': ['3.50', 'S/ 15.00', '2.1%', '120', 'S/ 0.65'],
        'Desviación': ['-37.1%', '+46.7%', '-42.9%', '-62.5%', '+46.2%'],
        'Estado': ['🔴 Activa', '🟡 Activa', '🟢 Resuelta', '🟢 Resuelta', '🟢 Resuelta']
    }

    df_anomalies = pd.DataFrame(anomalies_data)

    st.dataframe(df_anomalies, use_container_width=True, height=300)

    st.markdown("---")

    # Configuración de alertas
    st.markdown("#### ⚙️ Configuración de Alertas")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.number_input("Sensibilidad (σ)", min_value=1.0, max_value=3.0, value=2.0, step=0.5,
                       help="Número de desviaciones estándar para detectar anomalías")

    with col2:
        st.multiselect("Métricas a Monitorear",
                      options=['ROAS', 'CPA', 'CTR', 'CVR', 'CPC', 'Conversiones'],
                      default=['ROAS', 'CPA', 'Conversiones'])

    with col3:
        st.multiselect("Plataformas",
                      options=['Meta', 'Google', 'TikTok'],
                      default=['Meta', 'Google', 'TikTok'])

    st.info("💡 **Tip:** Las anomalías se detectan usando control estadístico de procesos (SPC) con bandas de ±2σ")
