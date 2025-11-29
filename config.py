"""Configuration for external API synchronization."""
import os
import socket

# Server Configuration (para ESP32)
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")  # Escucha en todas las interfaces
SERVER_PORT = int(os.getenv("SERVER_PORT", "5000"))

# Obtener IP local de la máquina
def get_local_ip():
    """Obtiene la IP local de la máquina para usarla en ESP32."""
    try:
        # Conecta a un servidor público (no envía datos)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

LOCAL_IP = get_local_ip()

# External API Configuration
EXTERNAL_API_URL = os.getenv("EXTERNAL_API_URL", "https://api-externa.com/health-data")
EXTERNAL_API_KEY = os.getenv("EXTERNAL_API_KEY", "your-external-api-key-here")
EXTERNAL_API_TIMEOUT = int(os.getenv("EXTERNAL_API_TIMEOUT", "5"))  # seconds

# Sync Worker Configuration
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_INTERVAL = int(os.getenv("RETRY_INTERVAL", "60"))  # seconds between retry attempts
SYNC_INTERVAL = int(os.getenv("SYNC_INTERVAL", "10"))  # seconds between sync cycles

# Sync batch size (how many pending records to process per cycle)
SYNC_BATCH_SIZE = int(os.getenv("SYNC_BATCH_SIZE", "10"))

