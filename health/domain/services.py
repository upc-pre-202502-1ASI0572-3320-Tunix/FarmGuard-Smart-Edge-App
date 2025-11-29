"""Domain services for the Health-bounded context."""
from datetime import datetime, timezone
from typing import Optional

from dateutil.parser import parse

from health.domain.entities import HealthRecord


class HealthRecordService:
    """Service for managing health records."""

    def __init__(self):
        """Initialize the HealthRecordService.
        """

    @staticmethod
    def create_record(device_id: str, bpm: float, temperature: float, location: str, created_at: Optional[str]) -> HealthRecord:

        """Create a new health record.

                    Args:
                        device_id (str): Device identifier.
                        bpm (float): Heart rate in beats per minute.
                        created_at (str): ISO 8601 timestamp (e.g., '2025-06-04T18:23:00-05:00').

                    Returns:
                        HealthRecord: The created health record entity.

                    Raises:
                        ValueError: If BPM is invalid (not 0–200) or created_at is malformed.
                    """
        try:
            bpm = float(bpm)
            temperature = float(temperature)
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
            
            if not (0 <= bpm <= 200):
                raise ValueError("Invalid BPM value")
            if not (-200 <= temperature <= 200):
                raise ValueError("Invalid Temperature value")
            if created_at:
                parsed_created_at = parse(created_at).astimezone(timezone.utc)
            else:
                parsed_created_at = datetime.now(timezone.utc)
        except (ValueError, TypeError):
            raise ValueError("Invalid data format")

        return HealthRecord(device_id, bpm, bpm_status, temperature_status, temperature, location, parsed_created_at)
