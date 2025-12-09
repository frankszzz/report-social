import streamlit as st
from datetime import date, timedelta

def date_picker():
    """
    Component to select date range and comparison.
    """
    st.sidebar.subheader("Date Range")
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(date.today() - timedelta(days=30), date.today()),
        max_value=date.today()
    )
    
    compare_mode = st.sidebar.checkbox("Compare with previous period")
    
    return {
        "date_range": date_range,
        "compare_mode": compare_mode
    }
