import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app.etl.ga4_fetcher import GA4Fetcher
import asyncio

print("=" * 60)
print("Verificando datos de GA4 en diferentes rangos de fechas")
print("=" * 60)

fetcher = GA4Fetcher()

if not fetcher.client:
    print("\nERROR: No se pudo inicializar el cliente de GA4")
    sys.exit(1)

print(f"\nProperty ID: {fetcher.property_id}")
print("\nProbando diferentes rangos de fechas...\n")

async def test_date_range(days):
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    df = await fetcher.fetch_daily_metrics(start_date, end_date)
    return len(df)

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

for days in [1, 7, 14, 30, 60, 90, 180, 365]:
    try:
        count = loop.run_until_complete(test_date_range(days))
        status = "✅" if count > 0 else "❌"
        print(f"{status} Últimos {days:3d} días: {count:5d} filas")
    except Exception as e:
        print(f"❌ Últimos {days:3d} días: ERROR - {e}")

loop.close()

print("\n" + "=" * 60)
print("Si todos los rangos muestran 0 filas, posibles causas:")
print("  1. La propiedad GA4 no tiene tráfico registrado")
print("  2. La cuenta de servicio no tiene permisos de lectura")
print("  3. El Property ID es incorrecto")
print("=" * 60)
