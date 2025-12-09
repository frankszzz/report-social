# GA4 Data Integration - Quick Reference

## 🚀 Quick Start

Para ver los datos de Google Analytics 4 en el dashboard:

```bash
# Opción 1: Usar el script de inicio rápido
python start_dashboard.py

# Opción 2: Comando directo
streamlit run app/dashboard/streamlit_app.py
```

Luego navega a **"📊 Analytics Overview"** en el menú lateral.

---

## ✅ Lo que se implementó

1. **Instalación de dependencias de Google Analytics**
   - `google-analytics-data==0.18.8`
   - `google-auth==2.27.0`

2. **Nuevo módulo de transformación de datos**
   - `app/dashboard/analytics_data_transformer.py`
   - Convierte datos de GA4/Meta al formato del dashboard
   - Calcula métricas derivadas (ROAS, CPA, CPC, etc.)

3. **Actualización de Analytics Overview**
   - Ahora usa datos reales en lugar de datos mock
   - Manejo de errores robusto
   - Fallback a datos de ejemplo si hay problemas

---

## 📊 Datos que verás

### Fuentes de datos
- **Google Analytics 4**: Sesiones, usuarios, conversiones, ingresos
- **Meta Ads**: Inversión, impresiones, clicks, conversiones

### Métricas calculadas
- ROAS (Return on Ad Spend)
- CPA (Cost Per Acquisition)  
- CPC (Cost Per Click)
- Tasa de Conversión
- CTR (Click-Through Rate)

### Visualizaciones
- Sesiones por plataforma
- Conversiones por plataforma
- Inversión vs Ingresos
- ROAS por plataforma
- Distribución de tráfico
- Tablas detalladas

---

## 🔧 Configuración actual

```env
GA4_PROPERTY_ID=399557798
GA4_CREDENTIALS_JSON=./config/izistore-peru-b28281f6e861.json
```

✅ Credenciales verificadas y funcionando

---

## 🐛 Solución de problemas

### Si no ves datos:

1. **Verifica las credenciales**
   ```bash
   python test_ga4_integration.py
   ```

2. **Revisa el rango de fechas**
   - El dashboard muestra los últimos 30 días
   - Asegúrate de tener tráfico en ese período

3. **Verifica permisos**
   - La cuenta de servicio debe tener permisos de "Viewer" en GA4

### Si ves un error:

- El dashboard mostrará datos de ejemplo automáticamente
- Revisa el mensaje de error para más detalles
- Verifica que el archivo de credenciales existe

---

## 📝 Archivos modificados

- ✅ `app/dashboard/analytics_data_transformer.py` (NUEVO)
- ✅ `app/dashboard/pages/analytics_overview.py` (MODIFICADO)
- ✅ `requirements-dashboard.txt` (VERIFICADO)
- ✅ `test_ga4_integration.py` (NUEVO - para pruebas)
- ✅ `start_dashboard.py` (NUEVO - inicio rápido)

---

## 🎯 Próximos pasos sugeridos

1. **Personalizar rango de fechas** - Agregar selector de fechas
2. **Agregar más plataformas** - TikTok Ads, Google Ads directo
3. **Exportar datos** - Funcionalidad de descarga CSV/Excel
4. **Comparación de períodos** - Ver cambios vs período anterior
5. **Alertas automáticas** - Notificaciones de anomalías

---

## 📚 Documentación completa

Ver `walkthrough.md` para documentación detallada de la implementación.
