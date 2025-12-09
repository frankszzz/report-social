"""
Test script to verify GA4 connection and data retrieval
"""
import sys
import os
from datetime import datetime, timedelta

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=" * 60)
print("Testing GA4 Integration")
print("=" * 60)

# Test 1: Check environment variables
print("\n1. Checking environment variables...")
from dotenv import load_dotenv
load_dotenv()

ga4_property_id = os.getenv("GA4_PROPERTY_ID")
ga4_credentials = os.getenv("GA4_CREDENTIALS_JSON")

print(f"   GA4_PROPERTY_ID: {ga4_property_id}")
print(f"   GA4_CREDENTIALS_JSON: {ga4_credentials}")

if not ga4_property_id:
    print("   ❌ GA4_PROPERTY_ID not set")
else:
    print("   ✅ GA4_PROPERTY_ID configured")

if not ga4_credentials:
    print("   ❌ GA4_CREDENTIALS_JSON not set")
else:
    credentials_path = ga4_credentials
    if not os.path.isabs(credentials_path):
        credentials_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), credentials_path)
    
    if os.path.exists(credentials_path):
        print(f"   ✅ Credentials file exists at: {credentials_path}")
    else:
        print(f"   ❌ Credentials file not found at: {credentials_path}")

# Test 2: Initialize GA4 Fetcher
print("\n2. Initializing GA4 Fetcher...")
try:
    from app.etl.ga4_fetcher import GA4Fetcher
    fetcher = GA4Fetcher()
    
    if fetcher.client:
        print("   ✅ GA4 Client initialized successfully")
    else:
        print("   ❌ GA4 Client is None (check credentials)")
except Exception as e:
    print(f"   ❌ Error initializing GA4 Fetcher: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Fetch sample data
print("\n3. Fetching sample GA4 data (last 7 days)...")
try:
    import asyncio
    from app.etl.ga4_fetcher import GA4Fetcher
    
    fetcher = GA4Fetcher()
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=7)
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    df = loop.run_until_complete(fetcher.fetch_daily_metrics(start_date, end_date))
    loop.close()
    
    if not df.empty:
        print(f"   ✅ Fetched {len(df)} rows from GA4")
        print(f"\n   Sample data:")
        print(df.head().to_string())
    else:
        print("   ⚠️ No data returned (might be normal if no traffic in date range)")
        
except Exception as e:
    print(f"   ❌ Error fetching GA4 data: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test data transformer
print("\n4. Testing analytics data transformer...")
try:
    from app.dashboard.analytics_data_transformer import get_analytics_data
    
    analytics_df = get_analytics_data(days=7)
    
    if not analytics_df.empty:
        print(f"   ✅ Transformed {len(analytics_df)} analytics records")
        print(f"\n   Columns: {list(analytics_df.columns)}")
        print(f"\n   Sample data:")
        print(analytics_df.head().to_string())
    else:
        print("   ⚠️ No analytics data available")
        
except Exception as e:
    print(f"   ❌ Error in data transformer: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Test Complete")
print("=" * 60)
