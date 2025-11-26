# 🚀 Implementación de Sincronización Externa - Resumen

## ✅ Lo que se implementó

### 1. **Nuevos Campos en el Modelo de Datos** (Internos)

Se agregaron campos de sincronización a `health/infrastructure/models.py`:

```python
sync_status = CharField(default='pending')  # 'pending', 'sent', 'failed'
sent_at = DateTimeField(null=True)         # Timestamp de envío exitoso
retry_count = IntegerField(default=0)      # Número de reintentos
last_error = CharField(null=True)          # Último mensaje de error
```

**Importante:** Estos campos NO se envían al IoT ni a la API externa, son solo internos.

---

### 2. **Servicio de Sincronización Background**

Nuevo archivo: `health/infrastructure/sync_service.py`

**Funcionalidades:**
- ✅ Worker que corre en un thread separado
- ✅ Revisa cada 10 segundos si hay registros pendientes
- ✅ Envía datos a la API externa configurada
- ✅ Maneja reintentos automáticos (hasta 3 intentos)
- ✅ Actualiza estados de sincronización
- ✅ Logging detallado de éxitos/fallos

---

### 3. **Archivo de Configuración**

Nuevo archivo: `config.py`

Variables de entorno soportadas:
- `EXTERNAL_API_URL`: URL del endpoint externo
- `EXTERNAL_API_KEY`: API key para autenticación
- `EXTERNAL_API_TIMEOUT`: Timeout en segundos
- `MAX_RETRIES`: Reintentos máximos (default: 3)
- `SYNC_INTERVAL`: Segundos entre ciclos de sync (default: 10)
- `SYNC_BATCH_SIZE`: Registros por ciclo (default: 10)

---

### 4. **Endpoints de Monitoreo**

Nuevo archivo: `health/interfaces/monitoring.py`

**Endpoints:**

#### GET `/api/v1/monitoring/sync-status`
Devuelve estadísticas de sincronización:
```json
{
  "total_records": 150,
  "pending": 5,
  "sent": 140,
  "failed": 5,
  "sync_rate": "93.3%"
}
```

#### GET `/api/v1/monitoring/failed-records`
Lista de registros fallidos con detalles de error.

---

### 5. **Dependencias Actualizadas**

Agregado a `requirements.txt`:
- `requests==2.32.3` (para llamadas HTTP a API externa)

---

### 6. **Documentación Completa**

El `README.md` fue actualizado con:
- Arquitectura de sincronización Store-and-Forward
- Configuración de API externa
- Endpoints de monitoreo
- Guía de personalización
- Logs y troubleshooting

---

## 🔧 Próximos Pasos para Usar

### Paso 1: Detener la aplicación actual

Presiona `Ctrl+C` en la terminal donde está corriendo Flask, o cierra esa terminal.

### Paso 2: Eliminar base de datos antigua

```powershell
cd C:\Users\vladi\Documents\tunix\edge
Remove-Item -Force smart_band.db
```

### Paso 3: (Opcional) Configurar API externa

```powershell
copy .env.example .env
```

Edita `.env` con tus credenciales:
```env
EXTERNAL_API_URL=https://tu-api-real.com/endpoint
EXTERNAL_API_KEY=tu-key-real-aqui
```

### Paso 4: Reiniciar la aplicación

```powershell
.\venv\Scripts\Activate.ps1
python app.py
```

Deberías ver:
```
* Running on http://127.0.0.1:5000
INFO:health.infrastructure.sync_service:Sync service started
INFO:health.infrastructure.sync_service:Sync worker started. Checking every 10 seconds...
```

### Paso 5: Probar el flujo completo

1. Envía un POST con datos de salud (como antes)
2. Revisa el estado de sincronización:
   ```
   GET http://127.0.0.1:5000/api/v1/monitoring/sync-status
   ```
3. Si la API externa no está configurada, verás registros en estado "pending"
4. Una vez configures la API real, el worker los enviará automáticamente

---

## 🎯 Flujo de Datos

```
┌─────────────┐
│   ESP32     │
│   (IoT)     │
└──────┬──────┘
       │ POST /api/v1/health-monitoring/data-records
       │ (con device_id y X-API-Key)
       ▼
┌──────────────────────┐
│   Edge Service       │
│   (Flask)            │
│                      │
│  1. ✅ Valida IAM    │
│  2. ✅ Guarda SQLite │
│     sync_status='pending'
│  3. ✅ Responde 201  │
└──────────────────────┘
       │
       │ Respuesta inmediata al IoT
       ▼
    (ESP32 continúa)

       │
       │ Background Worker (cada 10s)
       ▼
┌──────────────────────┐
│  Sync Worker         │
│                      │
│  1. Busca pending    │
│  2. Envía a API      │
│  3. Actualiza estado │
└──────┬───────────────┘
       │
       │ POST con payload
       ▼
┌──────────────────────┐
│   API Externa        │
│   (Cloud)            │
└──────────────────────┘
```

---

## 📝 Notas Importantes

### ¿Qué pasa si la API externa está caída?

- ✅ El Edge sigue funcionando normalmente
- ✅ Los datos se guardan en SQLite con estado "pending"
- ✅ El worker reintenta cada 10 segundos
- ✅ Después de 3 intentos fallidos, marca como "failed"
- ✅ Puedes consultar registros fallidos en `/api/v1/monitoring/failed-records`

### ¿Cómo personalizar el formato de envío?

Edita la función `_prepare_payload()` en `health/infrastructure/sync_service.py`:

```python
def _prepare_payload(self, record: HealthRecord) -> dict:
    # Ajusta según tu API externa
    return {
        "deviceId": record.device_id,  # Cambiar nombres de campos
        "heartRate": record.bpm,
        "bodyTemp": record.temperature,
        # ... agregar/quitar campos según necesites
    }
```

### ¿Cómo cambiar la autenticación?

Edita los headers en `_send_record()`:

```python
headers = {
    "Content-Type": "application/json",
    # Opción 1: Bearer token
    "Authorization": f"Bearer {EXTERNAL_API_KEY}",
    
    # Opción 2: API Key
    # "X-API-Key": EXTERNAL_API_KEY,
    
    # Opción 3: Custom header
    # "X-Custom-Auth": EXTERNAL_API_KEY,
}
```

---

## 🐛 Troubleshooting

### "Connection error" en logs

- Verifica que `EXTERNAL_API_URL` sea accesible desde tu máquina
- Prueba la URL manualmente con curl/Postman

### "Request timeout"

- Aumenta `EXTERNAL_API_TIMEOUT` en `.env`
- Verifica que la API externa responda rápido

### Muchos registros "failed"

- Revisa los logs: busca el mensaje de error específico
- Consulta `/api/v1/monitoring/failed-records` para ver detalles
- Verifica credenciales y formato de payload

### Base de datos con campos viejos

```powershell
# Detener Flask (Ctrl+C)
Remove-Item -Force smart_band.db
# Reiniciar Flask
python app.py
```

---

## ✨ Ventajas de esta Implementación

1. ✅ **Desacoplamiento**: El IoT no depende de la API externa
2. ✅ **Resiliencia**: Tolera fallos temporales de red/API
3. ✅ **No blocking**: Respuestas rápidas al ESP32
4. ✅ **Trazabilidad**: Sabes exactamente qué se envió y qué falló
5. ✅ **Configurable**: Fácil ajustar reintentos, timeouts, etc.
6. ✅ **Monitoreable**: Endpoints para ver estado en tiempo real
7. ✅ **Sin pérdida de datos**: Cada medición se preserva y sincroniza

---

## 🎓 Para el Proyecto FarmGuard

Esta arquitectura es ideal para datos de salud porque:

- 🚑 **Críticos**: Cada medición cuenta (no promedios)
- 📍 **Trazables**: Timestamp exacto de cada evento
- 🔄 **Confiables**: Se reintenta hasta asegurar el envío
- ⚡ **Rápidos**: El dispositivo no espera por la nube
- 📊 **Auditables**: Logs completos de todo el proceso

---

**Fecha de implementación:** 2025-11-26  
**Versión:** 1.0  
**Status:** ✅ Lista para usar

