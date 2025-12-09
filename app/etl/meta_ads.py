from . import BaseFetcher
import pandas as pd
from datetime import date
from typing import List, Dict, Any
import os
import requests

class MetaAdsFetcher(BaseFetcher):
    def __init__(self):
        super().__init__("meta")
        self.account_id = os.getenv("META_AD_ACCOUNT_ID", "").replace("act_", "")
        self.access_token = os.getenv("META_ACCESS_TOKEN")
        self.api_version = "v21.0"
        self.base_url = f"https://graph.facebook.com/{self.api_version}"

        # Tasa de conversión USD a moneda local (PEN para Perú)
        self.usd_to_local = float(os.getenv("USD_TO_PEN_RATE", "3.75"))

    def _make_request(self, endpoint: str, params: dict) -> dict:
        """Helper para hacer requests a la API de Meta"""
        params['access_token'] = self.access_token
        url = f"{self.base_url}/{endpoint}"

        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()

    async def fetch_daily_metrics(self, start_date: date, end_date: date) -> pd.DataFrame:
        """
        Obtiene métricas diarias de Meta Ads
        Meta reporta en USD, convertimos a PEN
        """
        print(f"🔵 Fetching Meta Ads data from {start_date} to {end_date}")

        if not self.access_token:
            print("⚠️ META_ACCESS_TOKEN no configurado, retornando datos vacíos")
            return pd.DataFrame()

        try:
            # Configurar parámetros para el Insights API
            params = {
                'level': 'ad',
                'fields': ','.join([
                    'campaign_id',
                    'campaign_name',
                    'adset_id',
                    'adset_name',
                    'ad_id',
                    'ad_name',
                    'impressions',
                    'clicks',
                    'spend',
                    'actions',
                    'action_values',
                    'cpc',
                    'cpm',
                    'ctr',
                    'frequency'
                ]),
                'time_range': f"{{'since':'{start_date}','until':'{end_date}'}}",
                'time_increment': '1',
                'limit': '1000'
            }

            # Hacer request al Insights endpoint
            endpoint = f"act_{self.account_id}/insights"
            data = self._make_request(endpoint, params)

            if 'data' not in data or len(data['data']) == 0:
                print("⚠️ No se encontraron datos para el rango especificado")
                return pd.DataFrame()

            # Procesar los datos
            records = []
            for insight in data['data']:
                # Extraer conversiones de actions
                conversions = 0
                conversion_value = 0

                if 'actions' in insight:
                    for action in insight['actions']:
                        if action['action_type'] in ['purchase', 'omni_purchase', 'offsite_conversion.fb_pixel_purchase']:
                            conversions += int(action.get('value', 0))

                if 'action_values' in insight:
                    for action_value in insight['action_values']:
                        if action_value['action_type'] in ['purchase', 'omni_purchase', 'offsite_conversion.fb_pixel_purchase']:
                            conversion_value += float(action_value.get('value', 0))

                # Convertir USD a PEN
                spend_usd = float(insight.get('spend', 0))
                spend_local = spend_usd * self.usd_to_local

                conversion_value_usd = conversion_value
                conversion_value_local = conversion_value_usd * self.usd_to_local

                record = {
                    'date': insight.get('date_start'),
                    'platform': 'meta',
                    'campaign_id': insight.get('campaign_id'),
                    'campaign_name': insight.get('campaign_name'),
                    'adset_id': insight.get('adset_id'),
                    'adset_name': insight.get('adset_name'),
                    'ad_id': insight.get('ad_id'),
                    'ad_name': insight.get('ad_name'),
                    'impressions': int(insight.get('impressions', 0)),
                    'clicks': int(insight.get('clicks', 0)),
                    'spend': spend_local,  # Convertido a PEN
                    'conversions': conversions,
                    'conversion_value': conversion_value_local,  # Convertido a PEN
                    'cpc': float(insight.get('cpc', 0)) * self.usd_to_local,
                    'cpm': float(insight.get('cpm', 0)) * self.usd_to_local,
                    'ctr': float(insight.get('ctr', 0)),
                    'frequency': float(insight.get('frequency', 0))
                }
                records.append(record)

            df = pd.DataFrame(records)
            print(f"✅ Obtenidos {len(df)} registros de Meta Ads (USD→PEN: {self.usd_to_local})")
            return df

        except requests.exceptions.RequestException as e:
            print(f"❌ Error al obtener datos de Meta Ads: {e}")
            return pd.DataFrame()
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            return pd.DataFrame()

    async def fetch_campaigns(self) -> List[Dict[str, Any]]:
        """Obtiene lista de campañas activas"""
        if not self.access_token:
            return []

        try:
            params = {
                'fields': 'id,name,status,objective,daily_budget,lifetime_budget,created_time',
                'limit': '500'
            }

            endpoint = f"act_{self.account_id}/campaigns"
            data = self._make_request(endpoint, params)

            campaigns = []
            for campaign in data.get('data', []):
                campaigns.append({
                    'campaign_id': campaign['id'],
                    'name': campaign['name'],
                    'status': campaign['status'],
                    'platform': 'meta',
                    'objective': campaign.get('objective'),
                    'daily_budget': float(campaign.get('daily_budget', 0)) * self.usd_to_local / 100 if campaign.get('daily_budget') else None,
                    'lifetime_budget': float(campaign.get('lifetime_budget', 0)) * self.usd_to_local / 100 if campaign.get('lifetime_budget') else None,
                    'created_at': campaign.get('created_time')
                })

            print(f"✅ Obtenidas {len(campaigns)} campañas de Meta")
            return campaigns

        except Exception as e:
            print(f"❌ Error al obtener campañas: {e}")
            return []

    async def fetch_adsets(self) -> List[Dict[str, Any]]:
        """Obtiene lista de adsets activos"""
        if not self.access_token:
            return []

        try:
            params = {
                'fields': 'id,name,status,campaign_id,daily_budget,lifetime_budget,targeting,created_time',
                'limit': '1000'
            }

            endpoint = f"act_{self.account_id}/adsets"
            data = self._make_request(endpoint, params)

            adsets = []
            for adset in data.get('data', []):
                adsets.append({
                    'adset_id': adset['id'],
                    'campaign_id': adset['campaign_id'],
                    'name': adset['name'],
                    'status': adset['status'],
                    'platform': 'meta',
                    'daily_budget': float(adset.get('daily_budget', 0)) * self.usd_to_local / 100 if adset.get('daily_budget') else None,
                    'lifetime_budget': float(adset.get('lifetime_budget', 0)) * self.usd_to_local / 100 if adset.get('lifetime_budget') else None,
                    'created_at': adset.get('created_time')
                })

            print(f"✅ Obtenidos {len(adsets)} adsets de Meta")
            return adsets

        except Exception as e:
            print(f"❌ Error al obtener adsets: {e}")
            return []

    async def fetch_ads(self) -> List[Dict[str, Any]]:
        """Obtiene lista de anuncios activos"""
        if not self.access_token:
            return []

        try:
            params = {
                'fields': 'id,name,status,adset_id,campaign_id,creative{id,name,title,body},created_time',
                'limit': '2000'
            }

            endpoint = f"act_{self.account_id}/ads"
            data = self._make_request(endpoint, params)

            ads = []
            for ad in data.get('data', []):
                creative = ad.get('creative', {})
                ads.append({
                    'ad_id': ad['id'],
                    'adset_id': ad['adset_id'],
                    'campaign_id': ad['campaign_id'],
                    'name': ad['name'],
                    'status': ad['status'],
                    'platform': 'meta',
                    'creative_id': creative.get('id'),
                    'creative_title': creative.get('title'),
                    'creative_body': creative.get('body'),
                    'created_at': ad.get('created_time')
                })

            print(f"✅ Obtenidos {len(ads)} anuncios de Meta")
            return ads

        except Exception as e:
            print(f"❌ Error al obtener anuncios: {e}")
            return []

    async def fetch_ads_insights(self, start_date: date, end_date: date) -> pd.DataFrame:
        """Obtiene métricas de anuncios individuales con datos reales de Meta Ads API"""
        if not self.access_token:
            print("❌ No hay access token configurado")
            return pd.DataFrame()

        try:
            params = {
                'level': 'ad',
                'fields': 'ad_id,ad_name,adset_id,adset_name,campaign_id,campaign_name,impressions,clicks,spend,actions,action_values,cpc,cpm,ctr,frequency',
                'time_range': f"{{'since':'{start_date}','until':'{end_date}'}}",
                'time_increment': '1',
                'limit': '500'
            }

            endpoint = f"act_{self.account_id}/insights"
            data = self._make_request(endpoint, params)

            records = []
            for insight in data.get('data', []):
                # Convertir spend de USD a PEN
                spend_usd = float(insight.get('spend', 0))
                spend_local = spend_usd * self.usd_to_local

                # Extraer conversiones y valores
                actions = insight.get('actions', [])
                action_values = insight.get('action_values', [])

                conversions = sum(int(a.get('value', 0)) for a in actions
                                if a.get('action_type') in ['purchase', 'omni_purchase', 'offsite_conversion.fb_pixel_purchase'])

                conversion_value_usd = sum(float(a.get('value', 0)) for a in action_values
                                          if a.get('action_type') in ['purchase', 'omni_purchase', 'offsite_conversion.fb_pixel_purchase'])
                conversion_value_local = conversion_value_usd * self.usd_to_local

                record = {
                    'date': insight.get('date_start'),
                    'platform': 'Meta',
                    'campaign_id': insight.get('campaign_id'),
                    'campaign_name': insight.get('campaign_name'),
                    'adset_id': insight.get('adset_id'),
                    'adset_name': insight.get('adset_name'),
                    'ad_id': insight.get('ad_id'),
                    'ad_name': insight.get('ad_name'),
                    'impressions': int(insight.get('impressions', 0)),
                    'clicks': int(insight.get('clicks', 0)),
                    'spend': spend_local,
                    'conversions': conversions,
                    'conversion_value': conversion_value_local,
                    'cpc': float(insight.get('cpc', 0)) * self.usd_to_local,
                    'cpm': float(insight.get('cpm', 0)) * self.usd_to_local,
                    'ctr': float(insight.get('ctr', 0)),
                    'frequency': float(insight.get('frequency', 0))
                }
                records.append(record)

            df = pd.DataFrame(records)

            # Agrupar por anuncio para consolidar los días
            if not df.empty:
                df_grouped = df.groupby(['ad_id', 'ad_name', 'adset_id', 'adset_name', 'campaign_id', 'campaign_name', 'platform']).agg({
                    'impressions': 'sum',
                    'clicks': 'sum',
                    'spend': 'sum',
                    'conversions': 'sum',
                    'conversion_value': 'sum'
                }).reset_index()

                print(f"✅ Obtenidos {len(df_grouped)} anuncios con insights de Meta Ads")
                return df_grouped

            return df

        except requests.exceptions.RequestException as e:
            print(f"❌ Error al obtener insights de anuncios: {e}")
            return pd.DataFrame()
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            return pd.DataFrame()
