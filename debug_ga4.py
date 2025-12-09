"""
Debug script to check GA4 connection and data availability
"""
import sys
import os
from datetime import datetime, timedelta

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=" * 70)
print("🔍 GA4 Connection Debug")
print("=" * 70)

# Load environment
from dotenv import load_dotenv
load_dotenv()

ga4_property_id = os.getenv("GA4_PROPERTY_ID")
ga4_credentials = os.getenv("GA4_CREDENTIALS_JSON")

print(f"\n📋 Configuration:")
print(f"   Property ID: {ga4_property_id}")
print(f"   Credentials: {ga4_credentials}")

# Check credentials file
credentials_path = ga4_credentials
if not os.path.isabs(credentials_path):
    credentials_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), credentials_path)

print(f"   Full path: {credentials_path}")
print(f"   File exists: {os.path.exists(credentials_path)}")

# Try to initialize GA4 client
print(f"\n🔌 Testing GA4 Connection...")
try:
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    from google.oauth2 import service_account
    from google.analytics.data_v1beta.types import (
        DateRange,
        Dimension,
        Metric,
        RunReportRequest,
    )
    
    # Load credentials
    credentials = service_account.Credentials.from_service_account_file(
        credentials_path,
        scopes=["https://www.googleapis.com/auth/analytics.readonly"]
    )
    
    client = BetaAnalyticsDataClient(credentials=credentials)
    print("   ✅ Client initialized successfully")
    
    # Try a simple query for last 7 days
    print(f"\n📊 Fetching data (last 7 days)...")
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=7)
    
    print(f"   Date range: {start_date} to {end_date}")
    
    request = RunReportRequest(
        property=f"properties/{ga4_property_id}",
        dimensions=[
            Dimension(name="date"),
            Dimension(name="sessionSource"),
        ],
        metrics=[
            Metric(name="sessions"),
            Metric(name="activeUsers"),
        ],
        date_ranges=[DateRange(start_date=str(start_date), end_date=str(end_date))],
    )
    
    response = client.run_report(request)
    
    print(f"\n📈 Response:")
    print(f"   Row count: {response.row_count}")
    print(f"   Dimension headers: {[h.name for h in response.dimension_headers]}")
    print(f"   Metric headers: {[h.name for h in response.metric_headers]}")
    
    if response.row_count > 0:
        print(f"\n   ✅ Data found! Showing first 5 rows:")
        for i, row in enumerate(response.rows[:5]):
            date_val = row.dimension_values[0].value
            source = row.dimension_values[1].value
            sessions = row.metric_values[0].value
            users = row.metric_values[1].value
            print(f"      {i+1}. {date_val} | {source:20s} | Sessions: {sessions:>5s} | Users: {users:>5s}")
    else:
        print(f"\n   ⚠️ No data returned from GA4")
        print(f"\n   Possible reasons:")
        print(f"      1. No traffic in the selected date range")
        print(f"      2. Property ID is incorrect")
        print(f"      3. Service account doesn't have access to this property")
        print(f"      4. Data is still being processed (can take 24-48 hours)")
    
    # Try different date ranges
    print(f"\n🔍 Trying different date ranges...")
    
    for days_back in [1, 7, 30, 90]:
        start = datetime.now().date() - timedelta(days=days_back)
        end = datetime.now().date()
        
        request = RunReportRequest(
            property=f"properties/{ga4_property_id}",
            dimensions=[Dimension(name="date")],
            metrics=[Metric(name="sessions")],
            date_ranges=[DateRange(start_date=str(start), end_date=str(end))],
        )
        
        response = client.run_report(request)
        print(f"   Last {days_back:3d} days: {response.row_count:5d} rows")
        
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
