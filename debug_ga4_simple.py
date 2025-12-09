import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("GA4 Debug - Checking connection and data")
print("=" * 50)

from dotenv import load_dotenv
load_dotenv()

ga4_property_id = os.getenv("GA4_PROPERTY_ID")
ga4_credentials = os.getenv("GA4_CREDENTIALS_JSON")

print(f"Property ID: {ga4_property_id}")
print(f"Credentials file: {ga4_credentials}")

credentials_path = ga4_credentials
if not os.path.isabs(credentials_path):
    credentials_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), credentials_path)

print(f"Full path: {credentials_path}")
print(f"File exists: {os.path.exists(credentials_path)}")

try:
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    from google.oauth2 import service_account
    from google.analytics.data_v1beta.types import DateRange, Dimension, Metric, RunReportRequest
    
    credentials = service_account.Credentials.from_service_account_file(
        credentials_path,
        scopes=["https://www.googleapis.com/auth/analytics.readonly"]
    )
    
    client = BetaAnalyticsDataClient(credentials=credentials)
    print("\nClient initialized OK")
    
    # Test with last 7 days
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=7)
    
    print(f"\nQuerying data from {start_date} to {end_date}")
    
    request = RunReportRequest(
        property=f"properties/{ga4_property_id}",
        dimensions=[Dimension(name="date"), Dimension(name="sessionSource")],
        metrics=[Metric(name="sessions"), Metric(name="activeUsers")],
        date_ranges=[DateRange(start_date=str(start_date), end_date=str(end_date))],
    )
    
    response = client.run_report(request)
    
    print(f"\nRows returned: {response.row_count}")
    
    if response.row_count > 0:
        print("\nFirst 5 rows:")
        for i, row in enumerate(response.rows[:5]):
            date_val = row.dimension_values[0].value
            source = row.dimension_values[1].value
            sessions = row.metric_values[0].value
            users = row.metric_values[1].value
            print(f"  {date_val} | {source} | Sessions: {sessions} | Users: {users}")
    else:
        print("\nNo data found!")
        print("\nTrying different date ranges:")
        for days in [1, 7, 30, 90, 365]:
            start = datetime.now().date() - timedelta(days=days)
            end = datetime.now().date()
            req = RunReportRequest(
                property=f"properties/{ga4_property_id}",
                dimensions=[Dimension(name="date")],
                metrics=[Metric(name="sessions")],
                date_ranges=[DateRange(start_date=str(start), end_date=str(end))],
            )
            resp = client.run_report(req)
            print(f"  Last {days} days: {resp.row_count} rows")
        
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
