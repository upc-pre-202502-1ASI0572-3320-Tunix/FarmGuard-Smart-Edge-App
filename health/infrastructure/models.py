"""
Peewee ORM model for health records.

Defines the HealthRecord database table structure for storing health monitoring data.
"""
from peewee import Model, AutoField, FloatField, CharField, DateTimeField, IntegerField

from shared.infrastructure.database import db

class HealthRecord(Model):
    """
    ORM model for the health_records table.
    Represents a health record entry in the database.
    """
    id = AutoField()
    device_id = CharField()
    bpm = FloatField()
    bpm_status = CharField()
    temperature = FloatField()
    temperature_status = CharField()
    location = CharField()
    created_at = DateTimeField()

    # Campos internos para sincronización con API externa
    sync_status = CharField(default='pending')  # 'pending', 'sent', 'failed'
    sent_at = DateTimeField(null=True)  # Timestamp de envío exitoso
    retry_count = IntegerField(default=0)  # Número de reintentos
    last_error = CharField(null=True)  # Último mensaje de error

    class Meta:
        database = db
        table_name = 'health_records'

