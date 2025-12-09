# Cómo dar permisos a la cuenta de servicio en GA4

## 🔴 Problema identificado

La cuenta de servicio **NO tiene permisos** para acceder a tu propiedad de GA4 (ID: 399557798).

Error: `PermissionDenied: User does not have sufficient permissions`

## ✅ Solución: Agregar la cuenta de servicio a GA4

### Paso 1: Obtener el email de la cuenta de servicio

1. Abre el archivo de credenciales:
   ```
   config/izistore-peru-b28281f6e861.json
   ```

2. Busca el campo `client_email`, se verá algo como:
   ```
   "client_email": "nombre-servicio@proyecto.iam.gserviceaccount.com"
   ```

3. **Copia ese email completo**

### Paso 2: Agregar la cuenta de servicio en GA4

1. Ve a [Google Analytics](https://analytics.google.com/)

2. Selecciona tu propiedad (ID: 399557798)

3. Haz clic en **Admin** (⚙️ en la parte inferior izquierda)

4. En la columna **Property**, haz clic en **Property Access Management**

5. Haz clic en el botón **+** (Add users) en la esquina superior derecha

6. Pega el email de la cuenta de servicio que copiaste

7. Selecciona el rol: **Viewer** (es suficiente para leer datos)

8. Desmarca "Notify new users by email" (opcional)

9. Haz clic en **Add**

### Paso 3: Verificar que funciona

Ejecuta este comando para verificar:

```bash
python check_ga4_simple.py
```

Si ves datos (rows > 0), ¡funcionó! 🎉

---

## 📋 Información de tu configuración

- **Property ID**: 399557798 ✅
- **Measurement ID**: G-1LHH9KP87V ✅
- **Stream ID**: 5912576122 ✅
- **Archivo de credenciales**: config/izistore-peru-b28281f6e861.json ✅
- **Permisos de cuenta de servicio**: ❌ FALTA CONFIGURAR

---

## 🎯 Después de dar permisos

Una vez que agregues la cuenta de servicio con permisos de Viewer:

1. El dashboard mostrará datos reales automáticamente
2. Ya no verás datos de ejemplo
3. Verás tus métricas reales de GA4

---

## ❓ ¿Necesitas ayuda?

Si no puedes encontrar el email de la cuenta de servicio, ejecuta:

```bash
python -c "import json; f=open('config/izistore-peru-b28281f6e861.json'); d=json.load(f); print('Email:', d['client_email'])"
```

Esto te mostrará el email que necesitas agregar en GA4.
