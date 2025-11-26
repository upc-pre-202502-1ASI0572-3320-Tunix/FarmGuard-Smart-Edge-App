"""Background synchronization service for sending health records to external API."""
import threading
import time
import requests
from datetime import datetime
import logging

from health.infrastructure.models import HealthRecord
from config import (
    EXTERNAL_API_URL,
    EXTERNAL_API_KEY,
    EXTERNAL_API_TIMEOUT,
    MAX_RETRIES,
    SYNC_INTERVAL,
    SYNC_BATCH_SIZE,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SyncService:
    """Background service for synchronizing health records to external API."""

    def __init__(self):
        """Initialize the sync service."""
        self.is_running = False
        self.thread = None

    def start(self):
        """Start the background sync worker."""
        if self.is_running:
            logger.warning("Sync service is already running")
            return

        self.is_running = True
        self.thread = threading.Thread(target=self._sync_worker, daemon=True)
        self.thread.start()
        logger.info("Sync service started")

    def stop(self):
        """Stop the background sync worker."""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Sync service stopped")

    def _sync_worker(self):
        """Background worker that continuously syncs pending records."""
        logger.info(f"Sync worker started. Checking every {SYNC_INTERVAL} seconds...")

        while self.is_running:
            try:
                self._sync_pending_records()
            except Exception as e:
                logger.error(f"Error in sync worker: {e}", exc_info=True)

            # Wait before next sync cycle
            time.sleep(SYNC_INTERVAL)

    def _sync_pending_records(self):
        """Find and sync pending records to external API."""
        # Get pending records (including failed ones that haven't exceeded max retries)
        pending_records = (
            HealthRecord
            .select()
            .where(
                (HealthRecord.sync_status == 'pending') |
                ((HealthRecord.sync_status == 'failed') & (HealthRecord.retry_count < MAX_RETRIES))
            )
            .limit(SYNC_BATCH_SIZE)
        )

        records_count = pending_records.count()
        if records_count == 0:
            return

        logger.info(f"Found {records_count} records to sync")

        for record in pending_records:
            self._send_record(record)

    def _send_record(self, record: HealthRecord):
        """Send a single health record to external API.

        Args:
            record: HealthRecord instance to send
        """
        try:
            # Preparar payload para API externa (ajusta según la estructura requerida)
            payload = self._prepare_payload(record)

            # Headers para la API externa
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {EXTERNAL_API_KEY}",  # Ajusta según tu API
                # o usa: "X-API-Key": EXTERNAL_API_KEY
            }

            logger.info(f"Sending record {record.id} to external API...")

            # Enviar request a API externa
            response = requests.post(
                EXTERNAL_API_URL,
                json=payload,
                headers=headers,
                timeout=EXTERNAL_API_TIMEOUT
            )

            # Verificar respuesta
            if response.status_code in [200, 201]:
                # Éxito: marcar como enviado
                record.sync_status = 'sent'
                record.sent_at = datetime.utcnow()
                record.last_error = None
                record.save()
                logger.info(f"✓ Record {record.id} sent successfully")
            else:
                # Error de API: marcar como fallido
                self._handle_send_failure(
                    record,
                    f"API returned {response.status_code}: {response.text}"
                )

        except requests.Timeout:
            self._handle_send_failure(record, "Request timeout")
        except requests.ConnectionError:
            self._handle_send_failure(record, "Connection error")
        except Exception as e:
            self._handle_send_failure(record, f"Unexpected error: {str(e)}")

    def _prepare_payload(self, record: HealthRecord) -> dict:
        """Prepare payload for external API.

        Ajusta esta función según la estructura que requiera tu API externa.

        Args:
            record: HealthRecord instance

        Returns:
            dict: Payload for external API
        """
        # Ejemplo de estructura - AJUSTA SEGÚN TU API EXTERNA
        return {
            "device_id": record.device_id,
            "bpm": record.bpm,
            "bpm_status": record.bpm_status,
            "temperature": record.temperature,
            "temperature_status": record.temperature_status,
            "location": record.location,
            "timestamp": record.created_at.isoformat() + "Z"
        }

    def _handle_send_failure(self, record: HealthRecord, error_message: str):
        """Handle failed send attempt.

        Args:
            record: HealthRecord instance
            error_message: Error description
        """
        record.retry_count += 1
        record.last_error = error_message

        if record.retry_count >= MAX_RETRIES:
            record.sync_status = 'failed'
            logger.error(
                f"✗ Record {record.id} failed permanently after {MAX_RETRIES} retries. "
                f"Error: {error_message}"
            )
        else:
            record.sync_status = 'pending'
            logger.warning(
                f"✗ Record {record.id} failed (attempt {record.retry_count}/{MAX_RETRIES}). "
                f"Error: {error_message}"
            )

        record.save()


# Singleton instance
_sync_service_instance = None


def get_sync_service() -> SyncService:
    """Get or create the singleton sync service instance."""
    global _sync_service_instance
    if _sync_service_instance is None:
        _sync_service_instance = SyncService()
    return _sync_service_instance

