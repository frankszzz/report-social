from . import BaseFetcher
import pandas as pd
from datetime import date
from typing import List, Dict, Any
import os
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    RunReportRequest,
)
from google.oauth2 import service_account
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GA4Fetcher(BaseFetcher):
    def __init__(self):
        super().__init__("ga4")
        self.property_id = os.getenv("GA4_PROPERTY_ID")
        credentials_path = os.getenv("GA4_CREDENTIALS_JSON")

        # Initialize Google Analytics Data API client
        if credentials_path:
            # Convert relative path to absolute path
            if not os.path.isabs(credentials_path):
                # Get the project root directory (2 levels up from this file)
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                credentials_path = os.path.join(project_root, credentials_path.lstrip('./'))
            
            if os.path.exists(credentials_path):
                print(f"✅ Loading GA4 credentials from: {credentials_path}")
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_path,
                    scopes=["https://www.googleapis.com/auth/analytics.readonly"]
                )
                self.client = BetaAnalyticsDataClient(credentials=credentials)
            else:
                print(f"⚠️ GA4 credentials file not found at: {credentials_path}")
                self.client = None
        else:
            print("⚠️ GA4_CREDENTIALS_JSON not set in environment")
            self.client = None


    async def fetch_daily_metrics(self, start_date: date, end_date: date) -> pd.DataFrame:
        """
        Obtiene datos reales de Google Analytics 4
        GA4 reporta en PEN (Soles Peruanos) - sin conversión necesaria
        """
        if not self.client or not self.property_id:
            print("⚠️ GA4 no configurado correctamente")
            return pd.DataFrame()

        try:
            print(f"🟢 Fetching GA4 data from {start_date} to {end_date}")

            request = RunReportRequest(
                property=f"properties/{self.property_id}",
                dimensions=[
                    Dimension(name="date"),
                    Dimension(name="sessionSource"),
                    Dimension(name="sessionMedium"),
                    Dimension(name="sessionCampaignName"),
                    Dimension(name="sessionManualAdContent"),  # Ad Name
                    Dimension(name="sessionManualTerm"),  # AdSet/Keyword
                ],
                metrics=[
                    Metric(name="sessions"),
                    Metric(name="activeUsers"),
                    Metric(name="conversions"),
                    Metric(name="totalRevenue"),
                    Metric(name="ecommercePurchases"),
                    Metric(name="screenPageViews"),
                ],
                date_ranges=[DateRange(start_date=str(start_date), end_date=str(end_date))],
            )

            response = self.client.run_report(request)

            # Procesar respuesta
            records = []
            for row in response.rows:
                date_val = row.dimension_values[0].value
                source = row.dimension_values[1].value
                medium = row.dimension_values[2].value
                campaign = row.dimension_values[3].value
                ad_name = row.dimension_values[4].value
                adset_name = row.dimension_values[5].value

                # Determinar plataforma basado en source/medium
                platform = "Analytics"
                if "google" in source.lower() or "cpc" in medium.lower():
                    platform = "Google Ads"
                elif "facebook" in source.lower() or "fb" in source.lower() or "instagram" in source.lower():
                    platform = "Meta"
                elif "tiktok" in source.lower():
                    platform = "TikTok"

                sessions = int(row.metric_values[0].value or 0)
                users = int(row.metric_values[1].value or 0)
                conversions = float(row.metric_values[2].value or 0)
                revenue = float(row.metric_values[3].value or 0)
                purchases = int(row.metric_values[4].value or 0)
                pageviews = int(row.metric_values[5].value or 0)

                record = {
                    'date': date_val,
                    'platform': platform,
                    'source': source,
                    'medium': medium,
                    'campaign_name': campaign,
                    'adset_name': adset_name,
                    'ad_name': ad_name,
                    'sessions': sessions,
                    'users': users,
                    'conversions': conversions,
                    'conversion_value': revenue,  # GA4 reporta en PEN
                    'purchases': purchases,
                    'pageviews': pageviews,
                    'impressions': 0,  # GA4 no tiene impressions
                    'clicks': sessions,  # Aproximamos clicks = sessions
                    'spend': 0,  # GA4 no tiene spend directo
                }
                records.append(record)

            df = pd.DataFrame(records)
            print(f"✅ Obtenidos {len(df)} registros de GA4")
            return df

        except Exception as e:
            print(f"❌ Error al obtener datos de GA4: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()

    async def fetch_campaigns(self) -> List[Dict[str, Any]]:
        """Obtiene lista de campañas desde GA4"""
        if not self.client or not self.property_id:
            return []

        try:
            from datetime import datetime, timedelta
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=30)

            request = RunReportRequest(
                property=f"properties/{self.property_id}",
                dimensions=[
                    Dimension(name="sessionCampaignName"),
                    Dimension(name="sessionSource"),
                ],
                metrics=[
                    Metric(name="sessions"),
                    Metric(name="conversions"),
                ],
                date_ranges=[DateRange(start_date=str(start_date), end_date=str(end_date))],
            )

            response = self.client.run_report(request)

            campaigns = []
            for row in response.rows:
                campaign_name = row.dimension_values[0].value
                source = row.dimension_values[1].value

                if campaign_name and campaign_name != "(not set)":
                    campaigns.append({
                        'campaign_id': f"ga4_{campaign_name}",
                        'name': campaign_name,
                        'platform': 'Analytics',
                        'source': source,
                    })

            print(f"✅ Obtenidas {len(campaigns)} campañas de GA4")
            return campaigns

        except Exception as e:
            print(f"❌ Error al obtener campañas de GA4: {e}")
            return []

    async def fetch_adsets(self) -> List[Dict[str, Any]]:
        return []

    async def fetch_ads(self) -> List[Dict[str, Any]]:
        return []
