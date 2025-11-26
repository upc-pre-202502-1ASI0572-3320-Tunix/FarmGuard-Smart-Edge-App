"""Domain entities for the Health-bounded context."""
from datetime import datetime


class HealthRecord:
    """Represents a health record entity in the Health context.

    Attributes:
        id (int, optional): Unique identifier for the record.
        device_id (str): Identifier of the device that generated the record.
        bpm (float): Beats per minute (heart rate).
        created_at (datetime): Timestamp when the record was created.
    """

    def __init__(self, device_id: str, bpm: float, bpm_status: str, temperature_status: str, temperature: float, location: str, created_at: datetime, id: int = None):
        """Initialize a HealthRecord instance.

        Args:
            device_id (str): Device identifier.
            bpm (float): Heart rate in beats per minute.
            created_at (datetime): Creation timestamp.
            id (int, optional): Record identifier. Defaults to None.
        """
        self.id = id
        self.device_id = device_id
        self.bpm = bpm
        self.bpm_status = bpm_status
        self.temperature = temperature
        self.temperature_status = temperature_status
        self.location = location
        self.created_at = created_at