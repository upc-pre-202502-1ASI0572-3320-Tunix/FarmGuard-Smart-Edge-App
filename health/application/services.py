import requests  # <--- Importante
import logging
from health.domain.entities import HealthRecord
from health.domain.services import HealthRecordService
from health.infrastructure.repositories import HealthRecordRepository
from iam.infrastructure.repositories import DeviceRepository

# Configuración básica de logs (opcional pero recomendada)
logger = logging.getLogger(__name__)

class HealthRecordApplicationService:
    """Application service for creating health records."""

    def __init__(self):
        """Initialize the HealthRecordApplicationService."""
        self.health_record_repository = HealthRecordRepository()
        self.health_record_service = HealthRecordService()
        self.device_repository = DeviceRepository()
        # Endpoint de destino
        self.telemetry_endpoint = "https://www.ibrayan.dev/api/v1/telemetry"

    def create_health_record(
        self,
        device_id: str,
        bpm: float,
        temperature: float,
        location: str,
        created_at: str | None,
        api_key: str,
    ) -> HealthRecord:    
        """Create a health record after validating the device and send telemetry."""
        
        # 1. Validación (IAM)
        if not self.device_repository.find_by_id_and_api_key(device_id, api_key):
            raise ValueError("Device not found")

        # 2. Creación del objeto de dominio
        record = self.health_record_service.create_record(
            device_id, bpm, temperature, location, created_at
        )

        # 3. Guardado local (Persistencia principal)
        saved_record = self.health_record_repository.save(record)

        # 4. Envío de Telemetría (Llamada externa)
        self._send_telemetry(device_id, bpm, temperature, location)

        return saved_record

    def _send_telemetry(self, device_id: str, bpm: float, temperature: float, location: str):
        """Helper method to send data to external API without blocking the main flow on error."""
        payload = {
            "device_id": device_id,
            "bpm": bpm,
            "temperature": temperature,
            "location": location
        }

        try:
            # timeout=5 evita que tu app se congele si la API externa no responde
            response = requests.post(self.telemetry_endpoint, json=payload, timeout=5)
            
            if response.status_code in [200, 201]:
                logger.info(f"Telemetría enviada con éxito para {device_id}")
            else:
                logger.warning(f"Error enviando telemetría: {response.status_code} - {response.text}")

        except requests.exceptions.RequestException as e:
            # Capturamos errores de conexión para que NO rompan el flujo principal
            # El registro ya se guardó en la DB local, así que esto es solo un aviso.
            logger.error(f"Fallo al conectar con el servicio de telemetría: {e}")