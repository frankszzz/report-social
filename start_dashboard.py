"""
Quick start script to launch the dashboard
"""
import subprocess
import sys
import os

print("=" * 60)
print("🚀 Iniciando Dashboard de Marketing Analytics")
print("=" * 60)
print()
print("📊 El dashboard mostrará datos reales de:")
print("   - Google Analytics 4")
print("   - Meta Ads (Facebook/Instagram)")
print()
print("🔍 Para ver los datos de Analytics, navega a:")
print("   📊 Analytics Overview (en el menú lateral)")
print()
print("=" * 60)
print()

# Change to the correct directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Run streamlit
try:
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", 
        "app/dashboard/streamlit_app.py",
        "--server.headless", "false"
    ])
except KeyboardInterrupt:
    print("\n\n👋 Dashboard cerrado. ¡Hasta luego!")
except Exception as e:
    print(f"\n❌ Error al iniciar el dashboard: {e}")
    print("\nIntenta ejecutar manualmente:")
    print("  streamlit run app/dashboard/streamlit_app.py")
