import streamlit as st
from app.dashboard.components import kpi_selector, hierarchy_drilldown, date_picker
from app.dashboard.pages import funnel, campaigns, ads, anomalies, analytics_overview

# Configuración de página con tema oscuro
st.set_page_config(
    layout="wide",
    page_title="Marketing Analytics Dashboard",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# CSS personalizado para tema oscuro profesional con sinergia mejorada
st.markdown("""
<style>
    /* Tema oscuro principal */
    .stApp {
        background-color: #0e1117;
        color: #e5e7eb;
    }

    /* Tarjetas de métricas mejoradas */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 700;
        color: #ffffff;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }

    [data-testid="stMetricDelta"] {
        font-size: 1rem;
        font-weight: 600;
    }

    [data-testid="stMetricLabel"] {
        color: #9ca3af;
        font-size: 0.95rem;
        font-weight: 500;
    }

    /* Sidebar mejorado */
    section[data-testid="stSidebar"] {
        background-color: #1a1d24;
        border-right: 1px solid #2d3139;
    }

    section[data-testid="stSidebar"] .stMarkdown {
        color: #e5e7eb;
    }

    /* Botones y controles */
    .stButton>button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
    }

    .stButton>button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.5);
        transform: translateY(-2px);
    }

    /* Inputs y selectboxes */
    .stSelectbox, .stMultiSelect, .stTextInput, .stDateInput {
        color: #ffffff;
    }

    .stSelectbox > div > div {
        background-color: #1a1d24;
        border: 1px solid #2d3139;
        color: #ffffff;
    }

    /* Radio buttons */
    .stRadio > label {
        color: #e5e7eb;
        font-weight: 500;
    }

    .stRadio > div {
        background-color: #1a1d24;
        padding: 0.5rem;
        border-radius: 8px;
    }

    /* Títulos */
    h1, h2, h3 {
        color: #ffffff;
        font-weight: 700;
    }

    h1 {
        font-size: 2.5rem;
    }

    h2 {
        font-size: 2rem;
        color: #f3f4f6;
    }

    h3 {
        font-size: 1.5rem;
        color: #e5e7eb;
    }

    /* Párrafos y texto general */
    p {
        color: #d1d5db;
        line-height: 1.6;
    }

    /* Tarjetas de contenido */
    div[data-testid="stHorizontalBlock"] {
        gap: 1rem;
    }

    /* Gráficos */
    .js-plotly-plot {
        border-radius: 12px;
        background-color: #1a1d24;
        padding: 0.5rem;
    }

    /* Tablas y dataframes */
    .stDataFrame {
        background-color: #1a1d24;
        border-radius: 8px;
        overflow: hidden;
    }

    .stDataFrame table {
        color: #e5e7eb;
    }

    .stDataFrame thead tr th {
        background-color: #2d3139 !important;
        color: #ffffff !important;
        font-weight: 600;
        border-bottom: 2px solid #3b82f6;
    }

    .stDataFrame tbody tr:hover {
        background-color: #252a33 !important;
    }

    /* Alerts mejorados */
    .stAlert {
        border-radius: 8px;
        border-left: 4px solid;
    }

    div[data-baseweb="notification"] {
        background-color: #1a1d24;
        border-radius: 8px;
    }

    /* Info alert */
    .stInfo {
        background-color: rgba(59, 130, 246, 0.1);
        border-left-color: #3b82f6;
        color: #93c5fd;
    }

    /* Warning alert */
    .stWarning {
        background-color: rgba(245, 158, 11, 0.1);
        border-left-color: #f59e0b;
        color: #fcd34d;
    }

    /* Success alert */
    .stSuccess {
        background-color: rgba(16, 185, 129, 0.1);
        border-left-color: #10b981;
        color: #6ee7b7;
    }

    /* Error alert */
    .stError {
        background-color: rgba(239, 68, 68, 0.1);
        border-left-color: #ef4444;
        color: #fca5a5;
    }

    /* Divisores */
    hr {
        border-color: #2d3139;
        margin: 1.5rem 0;
    }

    /* Scrollbar personalizado */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #1a1d24;
    }

    ::-webkit-scrollbar-thumb {
        background: #3b82f6;
        border-radius: 5px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #2563eb;
    }
</style>
""", unsafe_allow_html=True)

# Header principal
st.markdown("""
    <div style="padding: 1.5rem 0; border-bottom: 1px solid #2d3139; margin-bottom: 2rem;">
        <h1 style="margin: 0; color: #ffffff;">📊 Marketing Analytics Dashboard</h1>
        <p style="color: #9ca3af; margin: 0.5rem 0 0 0;">Panel de análisis de métricas de marketing multicanal</p>
    </div>
""", unsafe_allow_html=True)

# Sidebar con mejor diseño
with st.sidebar:
    st.markdown("### 🎯 Filtros")
    st.markdown("---")

    dates = date_picker.date_picker()

    st.markdown("---")
    st.markdown("### 🔍 Jerarquía")
    hierarchy = hierarchy_drilldown.hierarchy_drilldown()

    st.markdown("---")
    st.markdown("### 📈 KPIs")
    kpis = kpi_selector.kpi_selector()

    st.markdown("---")
    st.markdown("### 🧭 Navegación")
    page = st.radio(
        "Ir a",
        ["🏠 Visión General", "📊 Analytics Overview", "🎯 Funnel", "📱 Campañas", "🎨 Anuncios", "⚠️ Anomalías"],
        label_visibility="collapsed"
    )

# Navegación de páginas
if "Analytics Overview" in page:
    analytics_overview.show()
elif "Funnel" in page:
    funnel.show()
elif "Campañas" in page:
    campaigns.show(hierarchy)
elif "Anuncios" in page:
    ads.show(hierarchy)
elif "Anomalías" in page:
    anomalies.show()
else:
    # Página de visión general con datos REALES
    from app.dashboard import data_fetcher

    st.markdown("### 📊 Métricas Principales - Últimos 7 Días")

    # Obtener datos reales de Meta
    meta_summary = data_fetcher.get_meta_summary(days=7)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="💰 Inversión Total (Meta)",
            value=data_fetcher.format_currency(meta_summary['spend']),
            help="Inversión total en Meta Ads (últimos 7 días)"
        )

    with col2:
        st.metric(
            label="💵 Facturación",
            value=data_fetcher.format_currency(meta_summary['revenue']),
            help="Revenue total de conversiones"
        )

    with col3:
        st.metric(
            label="🛒 Conversiones",
            value=data_fetcher.format_number(meta_summary['conversions']),
            help="Total de compras registradas"
        )

    with col4:
        st.metric(
            label="📊 ROAS Medio",
            value=f"{meta_summary['roas']:.2f}",
            help="Return On Ad Spend"
        )

    st.markdown("---")

    # Segunda fila de métricas
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="👁️ Impresiones",
            value=data_fetcher.format_number(meta_summary['impressions'])
        )

    with col2:
        st.metric(
            label="🖱️ Clicks",
            value=data_fetcher.format_number(meta_summary['clicks'])
        )

    with col3:
        st.metric(
            label="📊 CTR",
            value=data_fetcher.format_percentage(meta_summary['ctr'])
        )

    with col4:
        st.metric(
            label="💵 CPA",
            value=data_fetcher.format_currency(meta_summary['cpa'])
        )

    st.markdown("---")

    if meta_summary['spend'] > 0:
        st.success("✅ **Datos reales de Meta Ads** - Mostrando métricas de los últimos 7 días")
    else:
        st.warning("⚠️ **Sin datos de Meta Ads** - Verifica que las credenciales estén configuradas correctamente")

    st.info("💡 **Tip:** Usa el menú lateral para ver análisis detallados por campaña, anuncio y anomalías")
