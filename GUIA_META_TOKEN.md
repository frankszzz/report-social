# Guía: Cómo obtener un Access Token de Meta Ads válido

## Problema Actual
```
Error: Invalid OAuth access token - Cannot parse access token
```

Esto significa que el token proporcionado no es válido o está expirado.

## Solución: Generar un nuevo Access Token

### Opción 1: Token de Prueba (Recomendado para desarrollo)

1. **Ve al Graph API Explorer**
   - URL: https://developers.facebook.com/tools/explorer/

2. **Selecciona tu App**
   - En el dropdown "Meta App" (arriba a la derecha), selecciona: `2048002625673691`
   - Si no aparece, crea una nueva app de tipo "Business"

3. **Genera el Access Token**
   - Click en "Generate Access Token"
   - Autoriza los permisos necesarios

4. **Solicita los permisos requeridos**
   - Click en "Permissions" (botón con icono de engranaje)
   - Marca estos permisos:
     - `ads_read` ✅ (REQUERIDO)
     - `ads_management` ✅ (REQUERIDO)
     - `business_management` ✅
     - `read_insights` ✅ (REQUERIDO)
   - Click en "Generate Access Token" nuevamente

5. **Extiende el token (opcional pero recomendado)**
   - Los tokens cortos expiran en 1-2 horas
   - Para obtener un token de larga duración (60 días):

   ```bash
   curl -i -X GET "https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=2048002625673691&client_secret=3a73cc1aeb185db0670a938e71b8040a&fb_exchange_token=TU_TOKEN_CORTO_AQUI"
   ```

### Opción 2: Token del Business Manager (Producción)

1. **Ve a Meta Business Suite**
   - URL: https://business.facebook.com/settings/

2. **Configuración del Sistema > Herramientas Empresariales > Tokens de acceso**
   - Selecciona tu cuenta publicitaria
   - Genera un token del sistema con permisos permanentes

3. **Configuración de eventos y conversiones**
   - URL: https://business.facebook.com/events_manager2/
   - Configura el píxel de Meta para tracking de conversiones

## Verificación del Token

Una vez que tengas el nuevo token, pruébalo:

```bash
# En PowerShell o Git Bash
cd C:\Users\frank\OneDrive\Documentos\Sistemas\Dashboard-Look

# Reemplaza TU_NUEVO_TOKEN con el token que obtuviste
python -c "
import requests
token = 'TU_NUEVO_TOKEN'
account_id = '854104182765482'
url = f'https://graph.facebook.com/v21.0/act_{account_id}/campaigns'
params = {'access_token': token, 'fields': 'id,name,status', 'limit': '5'}
response = requests.get(url, params=params)
print(f'Status: {response.status_code}')
print(response.json())
"
```

Si ves un JSON con tus campañas, el token es válido! ✅

## Actualizar el .env

Una vez que tengas un token válido, actualiza el archivo `.env`:

```env
META_ACCESS_TOKEN=TU_NUEVO_TOKEN_AQUI
```

## Notas Importantes

1. **Tokens de corta duración**: Expiran en 1-2 horas
2. **Tokens de larga duración**: Expiran en 60 días
3. **Tokens del sistema**: No expiran, pero requieren configuración en Business Manager

## Permisos Necesarios

Para que el dashboard funcione correctamente, el token debe tener:

- ✅ `ads_read` - Leer campañas, adsets y ads
- ✅ `ads_management` - Gestionar campañas
- ✅ `read_insights` - Leer métricas e insights
- ✅ `business_management` - Acceso a la cuenta publicitaria

## Troubleshooting

### Error: "Cannot parse access token"
- El token está incompleto o tiene caracteres inválidos
- Copia el token completo sin espacios ni saltos de línea

### Error: "Permissions error"
- El token no tiene los permisos necesarios
- Regenera el token con los permisos correctos

### Error: "Invalid account ID"
- Verifica que el Account ID sea correcto
- Debe tener el formato: `act_854104182765482`

## Contacto

Si tienes problemas, revisa:
- Meta for Developers: https://developers.facebook.com/
- Graph API Reference: https://developers.facebook.com/docs/graph-api/reference/
- Marketing API: https://developers.facebook.com/docs/marketing-apis/
