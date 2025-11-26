"""Configuration for external API synchronization."""
import os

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

