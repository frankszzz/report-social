import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app.etl.ga4_fetcher import GA4Fetcher
import asyncio

print("Checking GA4 data availability...")
print("Property ID:", os.getenv("GA4_PROPERTY_ID"))

fetcher = GA4Fetcher()

if not fetcher.client:
    print("ERROR: Could not initialize GA4 client")
    sys.exit(1)

print("\nTesting different date ranges:\n")

async def test_date_range(days):
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    df = await fetcher.fetch_daily_metrics(start_date, end_date)
    return len(df)

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

results = {}
for days in [1, 7, 14, 30, 60, 90, 180, 365]:
    try:
        count = loop.run_until_complete(test_date_range(days))
        results[days] = count
        status = "OK" if count > 0 else "EMPTY"
        print(f"Last {days:3d} days: {count:5d} rows - {status}")
    except Exception as e:
        results[days] = -1
        print(f"Last {days:3d} days: ERROR - {str(e)[:50]}")

loop.close()

print("\n" + "="*50)
if all(v == 0 for v in results.values() if v >= 0):
    print("RESULT: No data found in any date range")
    print("\nPossible causes:")
    print("  1. GA4 property has no recorded traffic")
    print("  2. Service account lacks read permissions")
    print("  3. Incorrect Property ID")
    print("  4. Data still being processed (24-48h delay)")
else:
    print("RESULT: Data found in some date ranges")
    
print("="*50)
