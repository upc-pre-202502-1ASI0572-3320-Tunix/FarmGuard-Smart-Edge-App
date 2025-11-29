"""Flask application entry point for the Smart Band Edge Service."""

from flask import Flask

import iam.application.services
from health.interfaces.services import health_api
from health.interfaces.monitoring import monitoring_api
from iam.interfaces.services import iam_api
from shared.infrastructure.database import init_db
from health.infrastructure.sync_service import get_sync_service

app = Flask(__name__)
app.register_blueprint(iam_api)
app.register_blueprint(health_api)
app.register_blueprint(monitoring_api)

first_request = True

@app.before_request
def setup():
    """Initialize the database and create a test device before the first request."""
    global first_request
    if first_request:
        first_request = False
        init_db()
        auth_application_service = iam.application.services.AuthApplicationService()
        auth_application_service.get_or_create_test_device()

        # Iniciar servicio de sincronización en background
        sync_service = get_sync_service()
        sync_service.start()

if __name__ == "__main__":
    # Ejecutar en 0.0.0.0 permite conexiones desde cualquier interfaz de red (incluyendo ESP32)
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
