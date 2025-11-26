# FarmGuard-Smart-Edge-App


Servicio **Edge** de ejemplo para el proyecto **FarmGuard**.  

Expone un único endpoint HTTP para recibir datos de una banda inteligente
(frecuencia cardíaca, temperatura y ubicación) y guardarlos en una base de datos
local SQLite.

> ⚠️ **Importante**
>
> El servicio usa un IAM muy simple y hardcodeado.  
> Solo existe **un dispositivo de prueba**:
>
> - `device_id`: `smart-band-001`  
> - `api_key`: `test-api-key-123`

Cualquier request que no use esas credenciales será rechazada con `401`.

---

## 1. Requisitos

- Python 3.11 (o 3.10+)
- `pip`

---

## 2. Arquitectura de Sincronización

Este servicio Edge implementa un patrón **Store-and-Forward** para enviar datos a una API externa:

```
ESP32 → Edge Service → SQLite (buffer) → Worker Background → API Externa
         ↓ 200 OK
   Respuesta inmediata
```

### Características:

- ✅ **Respuesta rápida al IoT**: El ESP32 recibe confirmación inmediata sin esperar la API externa
- ✅ **Tolerancia a fallos**: Si la API externa falla, los datos se guardan localmente y se reintenta automáticamente
- ✅ **Reintentos automáticos**: Hasta 3 reintentos con backoff exponencial
- ✅ **Monitoreo**: Endpoints para ver estado de sincronización
- ✅ **Sin pérdida de datos críticos**: Cada medición de salud se envía individualmente (no promedios)

### Campos Internos de Sincronización:

Los siguientes campos se agregan **solo internamente** en SQLite (no afectan el contrato con IoT ni API externa):

- `sync_status`: Estado de sincronización (`pending`, `sent`, `failed`)
- `sent_at`: Timestamp de envío exitoso
- `retry_count`: Número de reintentos realizados
- `last_error`: Último mensaje de error (si falló)

---

## 3. Instalación

1. Clonar o descargar este repositorio.

2. Crear un entorno virtual:

   **Windows (PowerShell)**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **macOS / Linux**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Instalar dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. **(Opcional)** Configurar API externa:

   Copia el archivo `.env.example` a `.env` y configura las variables:

   ```bash
   # Windows
   copy .env.example .env
   
   # Linux/Mac
   cp .env.example .env
   ```

   Edita `.env` con la URL y credenciales de tu API externa:

   ```env
   EXTERNAL_API_URL=https://tu-api-externa.com/endpoint
   EXTERNAL_API_KEY=tu-api-key-aqui
   ```

   > 💡 Si no configuras la API externa, el servicio funcionará normalmente pero los registros quedarán en estado `pending`.

---

## 4. Ejecución

Con el entorno virtual activado:

```bash
python app.py
```

Verás algo similar:

```text
* Serving Flask app 'app'
* Debug mode: on
* Running on http://127.0.0.1:5000
INFO:health.infrastructure.sync_service:Sync service started
INFO:health.infrastructure.sync_service:Sync worker started. Checking every 10 seconds...
```

En el primer request se inicializa:
- Base de datos SQLite `smart_band.db`
- Dispositivo de prueba `smart-band-001` con API key `test-api-key-123`
- **Worker de sincronización en background** (revisa datos pendientes cada 10 segundos)

> 💡 Si cambias el modelo y obtienes errores de columnas inexistentes,
> puedes borrar el archivo `smart_band.db` y volver a ejecutar `python app.py`
> para que la base se recree desde cero.

---

## 5. Autenticación (IAM simplificado)

Toda request al endpoint debe autenticarse con:

- `device_id` en el **body JSON**
- `api_key` en el header **`X-API-Key`** (o `x-api-key`)

Valores válidos (hardcodeados):

- `device_id`: `smart-band-001`
- `api_key`:  `test-api-key-123`

Si la combinación no es válida, la API responde:

```json
{
  "error": "Invalid device_id or API key"
}
```

con código HTTP `401 Unauthorized`.

Si falta alguno de los dos, responde:

```json
{
  "error": "Missing device_id or X-API-Key"
}
```

también con `401`.

---

## 6. Endpoints disponibles

### 6.1 Recepción de Datos del IoT

### POST `/api/v1/health-monitoring/data-records`

Crea un registro de datos vitales para el dispositivo.

- **URL local**

  ```text
  http://127.0.0.1:5000/api/v1/health-monitoring/data-records
  ```

- **Headers obligatorios**

  ```http
  Content-Type: application/json
  X-API-Key: test-api-key-123
  ```

- **Body JSON (ejemplo)**

  ```json
  {
    "device_id": "smart-band-001",
    "bpm": 45,
    "temperature": 45.0,
    "location": "-33.4489, -70.6693",
    "created_at": "2025-11-26T02:05:00Z"
  }
  ```

- **Campos**

  | Campo         | Tipo    | Obligatorio | Descripción                                               |
  |--------------|---------|------------|-----------------------------------------------------------|
  | `device_id`  | string  | Sí         | Identificador del dispositivo (ej: `smart-band-001`).    |
  | `bpm`        | number  | Sí         | Frecuencia cardíaca en latidos por minuto.               |
  | `temperature`| number  | Sí         | Temperatura corporal en °C.                              |
  | `location`   | string  | Sí         | Coordenadas o descripción de ubicación.                  |
  | `created_at` | string  | No         | Timestamp ISO 8601. Si se omite, se usa la hora actual.  |

- **Validaciones**

  - `0 <= bpm <= 200`
  - `-200 <= temperature <= 200`  
  - Si alguna validación falla, la API responde:

    ```json
    { "error": "Invalid data format" }
    ```

    o un mensaje más específico con código `400 Bad Request`.

- **Cálculo de estados**

  El servicio calcula automáticamente:

  - `bpm_status`
  - `temperature_status`

  con rangos (hardcodeados) como ejemplo:

  ```python
  bpm_status = (
      "CRITICAL"
      if bpm < 50 or bpm > 120
      else "WARNING"
      if bpm < 60 or bpm > 100
      else "NORMAL"
  )

  temperature_status = (
      "CRITICAL"
      if temperature < 35 or temperature >= 40
      else "WARNING"
      if 38 <= temperature < 40
      else "NORMAL"
  )
  ```

- **Respuesta 201 (ejemplo)**

  ```json
  {
    "id": 1,
    "device_id": "collar-001",
    "bpm": 45.0,
    "bpm_status": "CRITICAL",
    "temperature": 45.0,
    "temperature_status": "CRITICAL",
    "location": "-33.4489, -70.6693",
    "created_at": "2025-11-26T02:05:00+00:00Z"
  }
  ```

---

## 6. Prueba rápida con Postman

1. Método: **POST**
2. URL: `http://127.0.0.1:5000/api/v1/health-monitoring/data-records`
3. Pestaña **Headers**:

   | Key             | Value              |
   |----------------|--------------------|
   | `X-API-Key`    | `test-api-key-123` |
   | `Content-Type` | `application/json` |

4. Pestaña **Body** → `raw` → `JSON`:

   ```json
   {
     "device_id": "smart-band-001",
     "bpm": 45,
     "temperature": 45.0,
     "location": "-33.4489, -70.6693",
     "created_at": "2025-11-26T02:05:00Z"
   }
   ```

5. Click en **Send**.  
   Deberías ver un **`201 CREATED`** con el JSON del registro y los campos
   `bpm_status` y `temperature_status`.

---

## 7. Endpoints de Monitoreo

### 7.1 GET `/api/v1/monitoring/sync-status`

Obtiene estadísticas del estado de sincronización.

- **URL local**

  ```text
  http://127.0.0.1:5000/api/v1/monitoring/sync-status
  ```

- **Headers**: Ninguno requerido

- **Respuesta 200 (ejemplo)**

  ```json
  {
    "total_records": 150,
    "pending": 5,
    "sent": 140,
    "failed": 5,
    "sync_rate": "93.3%"
  }
  ```

### 7.2 GET `/api/v1/monitoring/failed-records`

Obtiene lista de registros que fallaron al sincronizar (últimos 50).

- **URL local**

  ```text
  http://127.0.0.1:5000/api/v1/monitoring/failed-records
  ```

- **Headers**: Ninguno requerido

- **Respuesta 200 (ejemplo)**

  ```json
  {
    "count": 2,
    "records": [
      {
        "id": 45,
        "device_id": "smart-band-001",
        "created_at": "2025-11-26T02:05:00Z",
        "retry_count": 3,
        "last_error": "Connection error"
      },
      {
        "id": 42,
        "device_id": "smart-band-001",
        "created_at": "2025-11-26T02:00:00Z",
        "retry_count": 3,
        "last_error": "API returned 500: Internal Server Error"
      }
    ]
  }
  ```

---

## 8. Configuración de la API Externa

Para configurar la API externa, edita el archivo `.env` (copiado desde `.env.example`):

```env
# URL del endpoint de la API externa
EXTERNAL_API_URL=https://tu-api-externa.com/endpoint

# API Key o token de autenticación
EXTERNAL_API_KEY=tu-api-key-aqui

# Timeout en segundos para requests a la API externa
EXTERNAL_API_TIMEOUT=5

# Número máximo de reintentos por registro fallido
MAX_RETRIES=3

# Intervalo en segundos entre ciclos de sincronización
SYNC_INTERVAL=10

# Cantidad de registros a procesar por ciclo
SYNC_BATCH_SIZE=10
```

### Ajustar Formato de Payload

Si tu API externa requiere un formato específico, edita la función `_prepare_payload()` en:

```
health/infrastructure/sync_service.py
```

Ejemplo actual:

```python
def _prepare_payload(self, record: HealthRecord) -> dict:
    return {
        "device_id": record.device_id,
        "bpm": record.bpm,
        "bpm_status": record.bpm_status,
        "temperature": record.temperature,
        "temperature_status": record.temperature_status,
        "location": record.location,
        "timestamp": record.created_at.isoformat() + "Z"
    }
```

### Ajustar Headers de Autenticación

Si tu API externa usa otro método de autenticación, edita los headers en `_send_record()`:

```python
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {EXTERNAL_API_KEY}",  # OAuth/JWT
    # o usa: "X-API-Key": EXTERNAL_API_KEY  # API Key simple
}
```

---

## 9. Logs y Monitoreo

El servicio de sincronización emite logs informativos:

```
INFO:health.infrastructure.sync_service:Sync service started
INFO:health.infrastructure.sync_service:Sync worker started. Checking every 10 seconds...
INFO:health.infrastructure.sync_service:Found 3 records to sync
INFO:health.infrastructure.sync_service:Sending record 45 to external API...
INFO:health.infrastructure.sync_service:✓ Record 45 sent successfully
WARNING:health.infrastructure.sync_service:✗ Record 46 failed (attempt 1/3). Error: Request timeout
ERROR:health.infrastructure.sync_service:✗ Record 47 failed permanently after 3 retries. Error: Connection error
```

---

## 10. Notas Importantes

### Diferencias con Datos Agrícolas

A diferencia de sistemas de agricultura IoT que pueden promediar datos:

- ❌ **NO se promedian mediciones**: Cada lectura de salud se envía individualmente
- ✅ **Cada dato es crítico**: Un pico anómalo puede indicar emergencia médica
- ✅ **Trazabilidad completa**: Todos los registros se guardan con su timestamp original
- ✅ **Reintentos inteligentes**: Si falla el envío, se reintenta automáticamente

### Pérdida de Datos del IoT

- Si el ESP32 pierde conexión y no logra enviar un dato → **se pierde**
- El Edge no almacena datos históricos del dispositivo
- El dispositivo envía periódicamente y si falla, intenta en el siguiente ciclo
- Una vez el dato llega al Edge, **se garantiza su persistencia y sincronización**

