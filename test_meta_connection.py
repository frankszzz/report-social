"""
Script de prueba para verificar la conexión con Meta Ads API
"""
import os
import sys
import asyncio
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.etl.meta_ads import MetaAdsFetcher

async def test_meta_connection():
    print("=" * 60)
    print("TEST DE CONEXION - META ADS API")
    print("=" * 60)

    # Mostrar configuración
    print("\n📋 Configuración:")
    access_token = os.getenv("META_ACCESS_TOKEN", "")
    account_id = os.getenv("META_AD_ACCOUNT_ID", "")
    usd_to_pen = os.getenv("USD_TO_PEN_RATE", "3.75")

    print(f"  • Access Token: {'✅ Configurado' if access_token else '❌ No configurado'}")
    print(f"  • Account ID: {account_id if account_id else '❌ No configurado'}")
    print(f"  • Tasa USD→PEN: {usd_to_pen}")

    if not access_token or not account_id:
        print("\n❌ ERROR: Faltan credenciales de Meta Ads")
        print("   Por favor configura META_ACCESS_TOKEN y META_AD_ACCOUNT_ID en el archivo .env")
        return

    # Crear fetcher
    fetcher = MetaAdsFetcher()

    # Test 1: Obtener campañas
    print("\n" + "=" * 60)
    print("TEST 1: Obtener Campañas")
    print("=" * 60)

    try:
        campaigns = await fetcher.fetch_campaigns()
        print(f"\n✅ Campañas obtenidas: {len(campaigns)}")

        if campaigns:
            print("\n📌 Primeras 3 campañas:")
            for i, campaign in enumerate(campaigns[:3], 1):
                print(f"\n  {i}. {campaign.get('name')}")
                print(f"     ID: {campaign.get('campaign_id')}")
                print(f"     Status: {campaign.get('status')}")
                print(f"     Objetivo: {campaign.get('objective')}")
                if campaign.get('daily_budget'):
                    print(f"     Presupuesto diario: S/ {campaign.get('daily_budget'):.2f}")
    except Exception as e:
        print(f"\n❌ Error al obtener campañas: {e}")

    # Test 2: Obtener métricas de los últimos 7 días
    print("\n" + "=" * 60)
    print("TEST 2: Obtener Métricas (Últimos 7 días)")
    print("=" * 60)

    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=7)

    print(f"\n📅 Rango: {start_date} → {end_date}")

    try:
        df = await fetcher.fetch_daily_metrics(start_date, end_date)

        if not df.empty:
            print(f"\n✅ Registros obtenidos: {len(df)}")

            # Resumen de métricas
            print("\n📊 Resumen de Métricas:")
            total_spend = df['spend'].sum()
            total_impressions = df['impressions'].sum()
            total_clicks = df['clicks'].sum()
            total_conversions = df['conversions'].sum()
            total_revenue = df['conversion_value'].sum()

            print(f"  • Inversión Total: S/ {total_spend:,.2f}")
            print(f"  • Impresiones: {total_impressions:,}")
            print(f"  • Clicks: {total_clicks:,}")
            print(f"  • Conversiones: {total_conversions:,}")
            print(f"  • Revenue: S/ {total_revenue:,.2f}")

            if total_spend > 0:
                roas = total_revenue / total_spend
                print(f"  • ROAS: {roas:.2f}")

            # Mostrar primeros 5 registros
            print("\n📋 Primeros 5 registros:")
            print(df[['date', 'campaign_name', 'impressions', 'clicks', 'spend', 'conversions']].head())

        else:
            print("\n⚠️ No se encontraron datos para el rango especificado")
            print("   Esto puede ser normal si no hay campañas activas en ese período")

    except Exception as e:
        print(f"\n❌ Error al obtener métricas: {e}")
        import traceback
        traceback.print_exc()

    # Test 3: Obtener AdSets
    print("\n" + "=" * 60)
    print("TEST 3: Obtener AdSets")
    print("=" * 60)

    try:
        adsets = await fetcher.fetch_adsets()
        print(f"\n✅ AdSets obtenidos: {len(adsets)}")

        if adsets:
            print(f"\n📌 Primeros 3 adsets:")
            for i, adset in enumerate(adsets[:3], 1):
                print(f"\n  {i}. {adset.get('name')}")
                print(f"     ID: {adset.get('adset_id')}")
                print(f"     Status: {adset.get('status')}")

    except Exception as e:
        print(f"\n❌ Error al obtener adsets: {e}")

    # Test 4: Obtener Ads
    print("\n" + "=" * 60)
    print("TEST 4: Obtener Anuncios")
    print("=" * 60)

    try:
        ads = await fetcher.fetch_ads()
        print(f"\n✅ Anuncios obtenidos: {len(ads)}")

        if ads:
            print(f"\n📌 Primeros 3 anuncios:")
            for i, ad in enumerate(ads[:3], 1):
                print(f"\n  {i}. {ad.get('name')}")
                print(f"     ID: {ad.get('ad_id')}")
                print(f"     Status: {ad.get('status')}")

    except Exception as e:
        print(f"\n❌ Error al obtener anuncios: {e}")

    print("\n" + "=" * 60)
    print("✅ TEST COMPLETADO")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_meta_connection())
