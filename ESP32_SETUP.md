# Configuración del ESP32 para conectarse al servidor FarmGuard

## Requisitos Previos

✅ El servidor debe estar ejecutándose en tu máquina:
```bash
python app.py
```

## Paso 1: Obtener la IP Local de tu Máquina

### Windows (PowerShell):
```powershell
ipconfig
```
Busca la línea **IPv4 Address** bajo tu adaptador de red activo (normalmente WiFi).

**Ejemplo:** `192.168.1.100`

### Cuerpo del Request (JSON)

**IMPORTANTE:** El campo `created_at` se genera automáticamente en el servidor, NO lo envíes:

```json
{
  "device_id": "smart-band-001",
  "bpm": 75,
  "temperature": 36.5,
  "location": "-33.4489, -70.6693"
}
```

### Linux/macOS (Terminal):
```bash
ifconfig
```

## Paso 2: Configurar el ESP32 (Arduino IDE)

### Código de Ejemplo en C++:

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// Configuración WiFi
const char* ssid = "TU_SSID";              // Nombre de tu red WiFi
const char* password = "TU_PASSWORD";      // Contraseña del WiFi
const char* serverIP = "192.168.1.100";    // ⚠️ CAMBIAR: IP local de tu máquina
const int serverPort = 5000;

// Configuración del dispositivo
const char* deviceID = "smart-band-001";
const char* apiKey = "test-api-key-123";

// URL del endpoint
String serverURL = String("http://") + serverIP + ":" + serverPort + "/api/v1/health-monitoring/data-records";

void setup() {
  Serial.begin(115200);
  delay(100);
  
  // Conectar a WiFi
  Serial.println();
  Serial.print("Conectando a WiFi: ");
  Serial.println(ssid);
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("✓ Conectado a WiFi!");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println();
    Serial.println("✗ No se pudo conectar a WiFi");
  }
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    // Datos de ejemplo
    DynamicJsonDocument doc(256);
    doc["device_id"] = deviceID;
    doc["bpm"] = random(60, 100);           // Simulación: BPM aleatorio
    doc["temperature"] = 36.5 + random(-5, 5) * 0.1;  // Simulación: Temperatura
    doc["location"] = "-33.4489, -70.6693"; // Coordenadas de ejemplo
    // Nota: created_at se genera automáticamente en el servidor
    
    // Convertir a string
    String payload;
    serializeJson(doc, payload);
    
    // Hacer POST request
    HTTPClient http;
    http.begin(serverURL);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("x-api-key", apiKey);
    
    Serial.println("📤 Enviando datos...");
    Serial.println(payload);
    
    int httpCode = http.POST(payload);
    
    if (httpCode == 201) {
      Serial.println("✓ Datos enviados correctamente (201)");
      String response = http.getString();
      Serial.println(response);
    } else if (httpCode == 401) {
      Serial.println("✗ Error 401: API Key o device_id inválido");
    } else if (httpCode == 400) {
      Serial.println("✗ Error 400: Datos inválidos");
    } else {
      Serial.print("✗ Error HTTP: ");
      Serial.println(httpCode);
    }
    
    http.end();
    
    // Esperar 5 segundos antes del siguiente envío
    delay(5000);
  } else {
    Serial.println("⚠️ WiFi desconectado");
    delay(1000);
  }
}
```

## Paso 3: Configurar Arduino IDE

1. **Instalar librerías necesarias:**
   - `WiFi` (incluida por defecto en ESP32)
   - `HTTPClient` (incluida por defecto en ESP32)
   - `ArduinoJson` (Sketch → Include Library → Manage Libraries → buscar "ArduinoJson" → instalar)

2. **Configurar placa:**
   - Tools → Board → ESP32 Wrover Module (o tu modelo específico)
   - Tools → Upload Speed → 115200

3. **Reemplazar valores:**
   - `TU_SSID` → Tu red WiFi
   - `TU_PASSWORD` → Contraseña del WiFi
   - `192.168.1.100` → **Tu IP local actual**

4. **Cargar código** → Verificar que compila sin errores

## Paso 4: Verificar Conexión

1. Abre el **Monitor Serial** en Arduino IDE (velocidad 115200)
2. El ESP32 debería mostrar:
   ```
   Conectando a WiFi: TU_SSID
   ✓ Conectado a WiFi!
   IP: 192.168.x.x
   📤 Enviando datos...
   ✓ Datos enviados correctamente (201)
   ```

## Troubleshooting

### ❌ "No se pudo conectar a WiFi"
- Verifica SSID y contraseña
- Asegúrate de que 2.4GHz esté habilitado (ESP32 no soporta 5GHz)

### ❌ "Error 401"
- Verifica que `deviceID = "smart-band-001"`
- Verifica que `apiKey = "test-api-key-123"`

### ❌ "Conexión rechazada"
- Verifica que la IP es correcta (ejecuta `ipconfig` nuevamente)
- Asegúrate de que el servidor está ejecutándose
- Comprueba que la máquina y ESP32 están en la **misma red WiFi**

### ❌ "Error 400"
- Valores de BPM fuera de rango (0-200)
- Valores de temperatura fuera de rango (-200 a 200)

## ⚠️ Importante: IP Dinámica

Si tu máquina tiene IP dinámica, la IP puede cambiar. Para evitar esto:

### Opción 1: Usar Nombre de Host (Recomendado)
Reemplaza la IP con el nombre de tu máquina:
```cpp
const char* serverIP = "NOMBRE-DE-MI-PC.local";  // En Windows
```

### Opción 2: Asignar IP Estática
En tu router WiFi, asigna una IP estática a tu máquina.

## URLs del Endpoint

| Endpoint | Método | URL |
|----------|--------|-----|
| Enviar datos | POST | `http://192.168.x.x:5000/api/v1/health-monitoring/data-records` |
| Ver sincronización | GET | `http://192.168.x.x:5000/api/v1/monitoring/sync-status` |
| Ver errores | GET | `http://192.168.x.x:5000/api/v1/monitoring/failed-records` |

**Headers necesarios:**
```
Content-Type: application/json
x-api-key: test-api-key-123
```


