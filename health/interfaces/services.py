"""Interface services for the Health-bounded context."""
from flask import Blueprint, request, jsonify

from health.application.services import HealthRecordApplicationService
from iam.interfaces.services import authenticate_request

health_api = Blueprint("health_api", __name__)

# Initialize dependencies
health_record_service = HealthRecordApplicationService()

@health_api.route("/api/v1/health-monitoring/data-records", methods=["POST"])
def create_health_record():
    """Handle POST requests to create a health record.

    Expects JSON with device_id, bpm, temperature, and location.
    created_at se genera automáticamente en el servidor si no se proporciona.

    Returns:
        tuple: (JSON response, status code).
    """

    auth_result = authenticate_request()
    if auth_result:
        return auth_result

    data = request.json
    try:
        device_id = data["device_id"]
        bpm = data["bpm"]
        temperature = data["temperature"]
        location = data["location"]
        # created_at es opcional - se genera automáticamente en el servidor
        created_at = data.get("created_at")

        record = health_record_service.create_health_record(
            device_id,
            bpm,
            temperature,
            location,
            created_at,
            request.headers.get("X-API-Key"),
        )

        return jsonify({
            "id": record.id,
            "device_id": record.device_id,
            "bpm": record.bpm,
            "bpm_status": record.bpm_status,
            "temperature": record.temperature,
            "temperature_status": record.temperature_status,
            "location": record.location,
            "created_at": record.created_at.isoformat() + "Z"
        }), 201
    except KeyError:
        return jsonify({"error": "Missing required fields"}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400