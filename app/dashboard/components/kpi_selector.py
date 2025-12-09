import streamlit as st

def kpi_selector():
    """
    Component to select which KPIs to display.
    """
    st.sidebar.subheader("KPI Configuration")
    
    available_kpis = [
        "Impressions", "Clicks", "CTR", "CPC", "CPM",
        "Sessions", "View Item", "Add to Cart", "Checkout", "Purchase", "CVR",
        "Revenue", "Orders", "AOV", "ROAS", "CPA",
        "Bounce Rate", "Avg Session Duration"
    ]

    default_kpis = ["Revenue", "ROAS", "CPA", "CVR"]
    
    selected_kpis = st.sidebar.multiselect(
        "Select KPIs to Display",
        options=available_kpis,
        default=default_kpis
    )
    
    return selected_kpis
