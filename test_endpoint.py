#!/usr/bin/env python
"""Script para probar el endpoint sin el ESP32"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"
HEADERS = {
    "Content-Type": "application/json",
    "x-api-key": "test-api-key-123"
}

# Datos de prueba
data = {
    "device_id": "smart-band-001",
    "bpm": 75,
    "temperature": 36.5,
    "location": "-33.4489, -70.6693"
}

print("=" * 60)
print("Probando endpoint: POST /api/v1/health-monitoring/data-records")
print("=" * 60)
print(f"\nURL: {BASE_URL}/api/v1/health-monitoring/data-records")
print(f"Headers: {json.dumps(HEADERS, indent=2)}")
print(f"Body: {json.dumps(data, indent=2)}")

try:
    response = requests.post(
        f"{BASE_URL}/api/v1/health-monitoring/data-records",
        json=data,
        headers=HEADERS,
        timeout=5
    )
    
    print(f"\n✓ Respuesta HTTP: {response.status_code}")
    print(f"Response Body:\n{json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        print("\n✅ ¡ÉXITO! El servidor está funcionando correctamente.")
    elif response.status_code == 401:
        print("\n❌ Error 401: Dispositivo o API Key inválidos")
    else:
        print(f"\n⚠️ Status code: {response.status_code}")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nVerifica que el servidor esté ejecutándose en http://127.0.0.1:5000")

