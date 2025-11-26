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

## 2. Instalación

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

---

## 3. Ejecución

Con el entorno virtual activado:

```bash
python app.py
```

Verás algo similar:

```text
* Serving Flask app 'app'
* Debug mode: on
* Running on http://127.0.0.1:5000
```

En el primer request se inicializa la base de datos SQLite `smart_band.db`
y se crea el dispositivo de prueba `smart-band-001` con API key
`test-api-key-123`.

> 💡 Si cambias el modelo y obtienes errores de columnas inexistentes,
> puedes borrar el archivo `smart_band.db` y volver a ejecutar `python app.py`
> para que la base se recree desde cero.

---

## 4. Autenticación (IAM simplificado)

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

## 5. Endpoint disponible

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
