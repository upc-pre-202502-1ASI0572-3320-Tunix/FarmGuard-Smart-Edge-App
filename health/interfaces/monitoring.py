"""Monitoring endpoints for sync service."""
from flask import Blueprint, jsonify

from health.infrastructure.models import HealthRecord

monitoring_api = Blueprint("monitoring_api", __name__)


@monitoring_api.route("/api/v1/monitoring/sync-status", methods=["GET"])
def get_sync_status():
    """Get synchronization status statistics.

    Returns:
        JSON with counts of pending, sent, and failed records.
    """
    try:
        pending_count = HealthRecord.select().where(
            HealthRecord.sync_status == 'pending'
        ).count()

        sent_count = HealthRecord.select().where(
            HealthRecord.sync_status == 'sent'
        ).count()

        failed_count = HealthRecord.select().where(
            HealthRecord.sync_status == 'failed'
        ).count()

        total_count = HealthRecord.select().count()

        return jsonify({
            "total_records": total_count,
            "pending": pending_count,
            "sent": sent_count,
            "failed": failed_count,
            "sync_rate": f"{(sent_count / total_count * 100):.1f}%" if total_count > 0 else "0%"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@monitoring_api.route("/api/v1/monitoring/failed-records", methods=["GET"])
def get_failed_records():
    """Get list of failed records with error details.

    Returns:
        JSON array with failed records information.
    """
    try:
        failed_records = (
            HealthRecord
            .select()
            .where(HealthRecord.sync_status == 'failed')
            .order_by(HealthRecord.created_at.desc())
            .limit(50)
        )

        records_list = []
        for record in failed_records:
            records_list.append({
                "id": record.id,
                "device_id": record.device_id,
                "created_at": record.created_at.isoformat() + "Z",
                "retry_count": record.retry_count,
                "last_error": record.last_error
            })

        return jsonify({
            "count": len(records_list),
            "records": records_list
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

