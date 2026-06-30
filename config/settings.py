"""
Configuration management for PickPro 2.0 API Automation Framework.
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration class."""

    def __init__(self):
        self.environment = os.getenv("ENVIRONMENT", "qa").lower()

        # Frontend Authentication URLs
        self.base_url_frontend_qa = os.getenv(
            "BASE_URL_FRONTEND_QA",
            "http://pickpro-frontend-qa.azurewebsites.net",
        )



        # Workstation Cookie Details
        self.workstation_id = os.getenv("WORKSTATION_ID")
        self.ws_name = os.getenv("WS_NAME")

        # Base URLs
        self.base_url = self._get_base_url()

        self.base_url_settings_qa = os.getenv(
            "BASE_URL_SETTINGS_QA",
            "https://pickpro-settings-service-qa.azurewebsites.net",
        )

        # BulkPro Settings API (proxied through BulkPro frontend)
        self.base_url_bulkpro_qa = os.getenv(
            "BASE_URL_BULKPRO_QA",
            "https://bulkpro-frontend-qa.azurewebsites.net/settings-api",
        )

        # BulkPro Frontend URL — used for token generation for BulkPro APIs
        self.base_url_bulkpro_frontend_qa = os.getenv(
            "BASE_URL_BULKPRO_FRONTEND_QA",
            "https://bulkpro-frontend-qa.azurewebsites.net",
        )


        # Authentication
        self.api_key = os.getenv("API_KEY")
        self.auth_token = os.getenv("AUTH_TOKEN")

        self.settings_auth_token = os.getenv(
            "SETTINGS_AUTH_TOKEN",
            self.auth_token,
        )

        self.order_service_auth_token = os.getenv(
            "ORDER_SERVICE_AUTH_TOKEN",
            self.auth_token,
        )

        # Credentials
        self.username = os.getenv("PICKPRO_USERNAME")
        self.password = os.getenv("PICKPRO_PASSWORD")

        # Timeout settings
        self.request_timeout = int(os.getenv("REQUEST_TIMEOUT", "30"))
        self.connection_timeout = int(os.getenv("CONNECTION_TIMEOUT", "10"))

        # Retry settings
        self.retry_total = int(os.getenv("RETRY_TOTAL", "3"))
        self.retry_backoff_factor = float(os.getenv("RETRY_BACKOFF_FACTOR", "1.0"))

        # Logging
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        self.log_to_file = os.getenv("LOG_TO_FILE", "true").lower() == "true"

        # Performance thresholds
        self.response_time_fast = float(os.getenv("RESPONSE_TIME_FAST", "5"))
        self.response_time_standard = float(os.getenv("RESPONSE_TIME_STANDARD", "10"))
        self.response_time_slow = float(os.getenv("RESPONSE_TIME_SLOW", "30"))

        # Parallel execution
        self.parallel_tests = os.getenv("PARALLEL_TESTS", "false").lower() == "true"
        self.max_workers = int(os.getenv("MAX_WORKERS", "4"))

        # Database / cache
        self.database_url = os.getenv("DATABASE_URL")
        self.redis_url = os.getenv("REDIS_URL")

        # SQL Server connection string for QA DB reference data lookups
        self.db_connection_string = os.getenv("DB_CONNECTION_STRING")

    def _get_base_url(self) -> str:
        """Return environment-specific base URL."""
        env_key = f"BASE_URL_{self.environment.upper()}"
        base_url = os.getenv(env_key)

        if not base_url:
            raise ValueError(
            f"{env_key} is not configured in environment variables or .env file.")

        return base_url.rstrip("/")

    def get_headers(self) -> dict:
        """Return default request headers."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "PickPro-2.0-API-Automation/1.0",
        }

        if self.api_key:
            headers["X-API-Key"] = self.api_key

        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"

        return headers

    def get_timeout(self) -> tuple:
        """Return timeout configuration."""
        return self.connection_timeout, self.request_timeout

    def is_valid_config(self) -> bool:
        """Validate configuration."""
        return bool(self.base_url)

    def __repr__(self) -> str:
        return (
            f"Config(environment='{self.environment}', "
            f"base_url='{self.base_url}')"
        )


config = Config()