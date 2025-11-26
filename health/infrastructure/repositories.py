"""
Repository for health record persistence.

Handles saving health records to the database using Peewee ORM models.
"""
from health.domain.entities import HealthRecord
from health.infrastructure.models import HealthRecord as HealthRecordModel


class HealthRecordRepository:
    """
    Repository for managing HealthRecord persistence.
    """
    @staticmethod
    def save(health_record) -> HealthRecord:
        """
        Save a HealthRecord entity to the database.
        Args:
            health_record (HealthRecord): The health record to save.
        Returns:
            HealthRecord: The saved health record with assigned ID.
        """
        record = HealthRecordModel.create(
            device_id   =   health_record.device_id,
            bpm         =   health_record.bpm,
            bpm_status  =   health_record.bpm_status,
            temperature =   health_record.temperature,
            temperature_status = health_record.temperature_status,
            location    =   health_record.location,
            created_at  =   health_record.created_at
        )
        return HealthRecord(
            health_record.device_id,
            health_record.bpm,
            health_record.bpm_status,
            health_record.temperature,
            health_record.temperature_status,
            health_record.location,
            health_record.created_at,
            record.id
        )

