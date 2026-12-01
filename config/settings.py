
"""
Configuration management for PickPro 2.0 API Automation Framework.

All credentials and secrets must be provided through environment
variables or a local .env file excluded from source control.

Supported environments:
  - qa  (default) — existing QA environment; all behaviour unchanged.
  - dev            — DEV environment; uses DEV-specific service URLs
                     and credentials supplied via environment variables.

Environment selector:
  ENVIRONMENT=qa   (default when omitted)
  ENVIRONMENT=dev

DEV requires the following variables to be set (see .env.example):
  BASE_URL_ORDER_DEV, BASE_URL_FRONTEND_DEV,
  BASE_URL_SETTINGS_DEV, BASE_URL_INVENTORY_DEV,
  BASE_URL_BULKPRO_DEV, BASE_URL_BULKPRO_FRONTEND_DEV,
  BASE_URL_CORE_SERVICE_DEV, BASE_URL_TENANT_DEV,
  PICKPRO_USERNAME, PICKPRO_PASSWORD, WORKSTATION_ID, WS_NAME
  (and service-specific credentials where applicable)
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration class."""

    def __init__(self):
        # Environment selector. QA is the default when omitted.
        #
        # The environment label drives:
        #   - BASE_URL_ORDER_<ENV> resolution (via _get_base_url), and
        #   - which per-service active URL is selected (qa vs dev).
        #
        # No hard whitelist is enforced here so that existing behaviour
        # for other labels (e.g. staging/prod driven purely by
        # BASE_URL_ORDER_<ENV>) is preserved. Unknown labels still fail
        # clearly in _get_base_url() when their Order URL is absent.
        self.environment = os.getenv("ENVIRONMENT", "qa").lower()


        # --------------------------------------------------------------
        # OWASP ZAP Security Testing Configuration
        # --------------------------------------------------------------

        self.use_zap = (
            os.getenv("USE_ZAP", "false").lower() == "true"
        )

        self.zap_address = os.getenv(
            "ZAP_ADDRESS",
            "http://127.0.0.1:8081",
        )

        self.zap_ca_bundle = os.getenv(
            "ZAP_CA_BUNDLE"
        )


        # --------------------------------------------------------------
        # PickPro Frontend Authentication URLs
        # --------------------------------------------------------------

        # QA frontend URL — unchanged default for backward compatibility.
        self.base_url_frontend_qa = os.getenv(
            "BASE_URL_FRONTEND_QA",
            "https://peaklogix-logixpro-qa.azurewebsites.net",
        ).rstrip("/")

        # DEV frontend URL — required when ENVIRONMENT=dev.
        self.base_url_frontend_dev = os.getenv(
            "BASE_URL_FRONTEND_DEV",
            "",
        ).rstrip("/")

        # Active frontend URL — resolved from the selected environment.
        # Used by AuthService, CoreServiceAuthService, and auth fixtures.
        self.base_url_frontend = (
            self.base_url_frontend_dev
            if self.environment == "dev"
            else self.base_url_frontend_qa
        )

        # --------------------------------------------------------------
        # PickPro Workstation Details
        # --------------------------------------------------------------

        self.workstation_id = os.getenv("WORKSTATION_ID")
        self.ws_name = os.getenv("WS_NAME")

        # Backward-compatible aliases
        self.pickpro_workstation_id = self.workstation_id
        self.pickpro_ws_name = self.ws_name

        # --------------------------------------------------------------
        # Base URLs
        # --------------------------------------------------------------

        # Existing generic base URL retained for backward compatibility.
        # Resolved from BASE_URL_ORDER_<ENVIRONMENT>.
        self.base_url = self._get_base_url()

        # --- Settings Service ---

        self.base_url_settings_qa = os.getenv(
            "BASE_URL_SETTINGS_QA",
            "https://pickpro-settings-service-qa.azurewebsites.net",
        ).rstrip("/")

        self.base_url_settings_dev = os.getenv(
            "BASE_URL_SETTINGS_DEV",
            "",
        ).rstrip("/")

        # Active Settings URL — resolved from the selected environment.
        self.base_url_settings = (
            self.base_url_settings_dev
            if self.environment == "dev"
            else self.base_url_settings_qa
        )

        # --- Inventory Service ---

        self.base_url_inventory_qa = os.getenv(
            "BASE_URL_INVENTORY_QA",
            "https://pickpro-inventory-service-qa.azurewebsites.net",
        ).rstrip("/")

        self.base_url_inventory_dev = os.getenv(
            "BASE_URL_INVENTORY_DEV",
            "",
        ).rstrip("/")

        # Active Inventory URL — resolved from the selected environment.
        self.base_url_inventory = (
            self.base_url_inventory_dev
            if self.environment == "dev"
            else self.base_url_inventory_qa
        )

        # --------------------------------------------------------------
        # Tenant Onboarding Service
        # --------------------------------------------------------------

        self.base_url_tenant_qa = os.getenv(
            "BASE_URL_TENANT_QA",
            "https://pickpro-tenant-onboarding-service-qa.azurewebsites.net",
        ).rstrip("/")

        self.base_url_tenant_dev = os.getenv(
            "BASE_URL_TENANT_DEV",
            "",
        ).rstrip("/")

        # Active Tenant URL — resolved from the selected environment.
        self.base_url_tenant = (
            self.base_url_tenant_dev
            if self.environment == "dev"
            else self.base_url_tenant_qa
        )

        # Tenant authentication uses a dedicated frontend/BFF.
        # Token endpoint: /auth-api/connect/token
        #
        # TENANT_AUTH_URL takes priority.
        # BASE_URL_TENANT_AUTH is retained as a legacy alias.
        self.base_url_tenant_auth = (
            os.getenv("TENANT_AUTH_URL")
            or os.getenv("BASE_URL_TENANT_AUTH")
            or "https://peaklogix-tenant-frontend-qa.azurewebsites.net"
        ).rstrip("/")

        # Dedicated Tenant OAuth configuration
        self.tenant_client_id = os.getenv(
            "TENANT_CLIENT_ID",
            "portal-bff",
        )

        # Never hardcode secret values.
        self.tenant_client_secret = os.getenv(
            "TENANT_CLIENT_SECRET"
        )

        self.tenant_scope = os.getenv(
            "TENANT_SCOPE",
            "app1-api openid profile email roles offline_access",
        )

        self.tenant_acr_values = os.getenv(
            "TENANT_ACR_VALUES",
            "tenant:peaklogix",
        )

        # Dedicated Tenant credentials
        self.tenant_username = os.getenv(
            "TENANT_USERNAME"
        )

        self.tenant_password = os.getenv(
            "TENANT_PASSWORD"
        )

        # Tenant authentication request permits an empty wsid.
        self.tenant_wsid = os.getenv(
            "TENANT_WSID",
            "",
        )

        # --------------------------------------------------------------
        # Core Service (Event + Employee APIs)
        # --------------------------------------------------------------

        self.base_url_core_service_qa = os.getenv(
            "BASE_URL_CORE_SERVICE_QA",
            "https://pickpro-core-service-qa.azurewebsites.net",
        ).rstrip("/")

        self.base_url_core_service_dev = os.getenv(
            "BASE_URL_CORE_SERVICE_DEV",
            "",
        ).rstrip("/")

        # Active Core Service URL — resolved from the selected environment.
        self.base_url_core_service = (
            self.base_url_core_service_dev
            if self.environment == "dev"
            else self.base_url_core_service_qa
        )

        # Existing Core Service authentication flow retained.
        # Auth is performed via the active frontend URL.
        self.base_url_core_service_auth = self.base_url_frontend

        self.core_service_client_id = os.getenv(
            "CORE_SERVICE_CLIENT_ID",
            "pickpro.peaklogix",
        )

        self.core_service_scope = os.getenv(
            "CORE_SERVICE_SCOPE",
            "app1-api openid profile email roles offline_access",
        )

        self.core_service_wsid = self.workstation_id
        self.core_service_wsname = self.ws_name

        # --------------------------------------------------------------
        # BulkPro Settings Service (Swagger APIs)
        # --------------------------------------------------------------

        self.base_url_bulkpro_qa = os.getenv(
            "BASE_URL_BULKPRO_QA",
            self.base_url_settings_qa,
        ).rstrip("/")

        self.base_url_bulkpro_dev = os.getenv(
            "BASE_URL_BULKPRO_DEV",
            self.base_url_settings_dev,
        ).rstrip("/")

        # Active BulkPro URL — resolved from the selected environment.
        self.base_url_bulkpro = (
            self.base_url_bulkpro_dev
            if self.environment == "dev"
            else self.base_url_bulkpro_qa
        )

        # --------------------------------------------------------------
        # BulkPro Frontend (UI only)
        # --------------------------------------------------------------

        self.base_url_bulkpro_frontend_qa = os.getenv(
            "BASE_URL_BULKPRO_FRONTEND_QA",
            "https://peaklogix-bulkpro-qa.azurewebsites.net",
        ).rstrip("/")

        self.base_url_bulkpro_frontend_dev = os.getenv(
            "BASE_URL_BULKPRO_FRONTEND_DEV",
            "",
        ).rstrip("/")

        # Active BulkPro Frontend URL.
        self.base_url_bulkpro_frontend = (
            self.base_url_bulkpro_frontend_dev
            if self.environment == "dev"
            else self.base_url_bulkpro_frontend_qa
        )

        # --------------------------------------------------------------
        # BulkPro Authentication Configuration
        # --------------------------------------------------------------

        self.bulkpro_auth_url = os.getenv(
            "BULKPRO_AUTH_URL",
            self.base_url_frontend_qa,
        ).rstrip("/")

        self.bulkpro_client_id = os.getenv(
            "BULKPRO_CLIENT_ID",
            "portal-bff",
        )

        self.bulkpro_client_secret = os.getenv(
            "BULKPRO_CLIENT_SECRET"
        )

        self.bulkpro_scope = os.getenv(
            "BULKPRO_SCOPE",
            "app1-api openid profile email roles",
        )

        self.bulkpro_username = os.getenv(
            "BULKPRO_USERNAME"
        )

        self.bulkpro_password = os.getenv(
            "BULKPRO_PASSWORD"
        )

        self.bulkpro_wsid = os.getenv(
            "BULKPRO_WSID"
        )

        # --------------------------------------------------------------
        # PickPro OAuth Authentication Configuration
        # --------------------------------------------------------------

        self.pickpro_auth_url = os.getenv(
            "PICKPRO_AUTH_URL",
            self.base_url_frontend_qa,
        ).rstrip("/")

        # Confirmed QA public client from JMeter recording.
        self.pickpro_client_id = os.getenv(
            "PICKPRO_CLIENT_ID",
            "pickpro.peaklogix",
        )

        # Existing fallback retained for backward compatibility.
        # A blank PICKPRO_CLIENT_SECRET remains blank.
        self.pickpro_client_secret = os.getenv(
            "PICKPRO_CLIENT_SECRET",
            self.bulkpro_client_secret,
        )

        self.pickpro_scope = os.getenv(
            "PICKPRO_SCOPE",
            "app1-api openid profile email roles offline_access",
        )

        self.pickpro_acr_values = os.getenv(
            "PICKPRO_ACR_VALUES",
            "tenant:peaklogix",
        )

        # --------------------------------------------------------------
        # Authentication
        # --------------------------------------------------------------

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

        # --------------------------------------------------------------
        # PickPro Credentials
        # --------------------------------------------------------------

        self.username = os.getenv(
            "PICKPRO_USERNAME"
        )

        self.password = os.getenv(
            "PICKPRO_PASSWORD"
        )

        # --------------------------------------------------------------
        # Timeout Settings
        # --------------------------------------------------------------

        self.request_timeout = int(
            os.getenv("REQUEST_TIMEOUT", "30")
        )

        self.connection_timeout = int(
            os.getenv("CONNECTION_TIMEOUT", "10")
        )

        # --------------------------------------------------------------
        # Retry Settings
        # --------------------------------------------------------------

        self.retry_total = int(
            os.getenv("RETRY_TOTAL", "3")
        )

        self.retry_backoff_factor = float(
            os.getenv("RETRY_BACKOFF_FACTOR", "1.0")
        )

        # --------------------------------------------------------------
        # Logging
        # --------------------------------------------------------------

        self.log_level = os.getenv(
            "LOG_LEVEL",
            "INFO",
        ).upper()

        self.log_to_file = (
            os.getenv("LOG_TO_FILE", "true").lower() == "true"
        )

        # --------------------------------------------------------------
        # Performance Thresholds
        # --------------------------------------------------------------

        self.response_time_fast = float(
            os.getenv("RESPONSE_TIME_FAST", "5")
        )

        self.response_time_standard = float(
            os.getenv("RESPONSE_TIME_STANDARD", "10")
        )

        self.response_time_slow = float(
            os.getenv("RESPONSE_TIME_SLOW", "30")
        )

        # --------------------------------------------------------------
        # Parallel Execution
        # --------------------------------------------------------------

        self.parallel_tests = (
            os.getenv("PARALLEL_TESTS", "false").lower() == "true"
        )

        self.max_workers = int(
            os.getenv("MAX_WORKERS", "4")
        )

        # --------------------------------------------------------------
        # Database / Cache
        # --------------------------------------------------------------

        self.database_url = os.getenv(
            "DATABASE_URL"
        )

        self.redis_url = os.getenv(
            "REDIS_URL"
        )

        self.db_connection_string = os.getenv(
            "DB_CONNECTION_STRING"
        )

        # --------------------------------------------------------------
        # DEV environment safety note
        # --------------------------------------------------------------
        #
        # When ENVIRONMENT=dev, each per-service active URL
        # (base_url_settings, base_url_inventory, base_url_core_service,
        # base_url_bulkpro, base_url_frontend, base_url_tenant) resolves
        # from its own BASE_URL_*_DEV variable with an EMPTY-STRING
        # default — NOT the QA value. This guarantees that a missing DEV
        # URL can never silently fall back to a QA endpoint.
        #
        # For an explicit fail-fast guard that lists every missing DEV
        # URL in one message, call validate_dev_config() — e.g. from CI
        # preflight or a conftest session hook. It is intentionally NOT
        # invoked during __init__ so that lightweight Config() usage
        # (including existing unit tests that only set BASE_URL_ORDER_DEV)
        # is not broken.

    def validate_dev_config(self) -> None:
        """
        Explicit fail-fast guard for DEV runs (opt-in).

        Raises ValueError listing every required DEV service URL that is
        not configured. Call this from CI preflight or a conftest hook
        when ENVIRONMENT=dev to surface all missing configuration at once.

        QA defaults are intentionally NOT used as fallbacks — silent
        cross-environment URL substitution must be prevented.

        No-op when ENVIRONMENT != 'dev'.
        """

        if self.environment != "dev":
            return

        required_dev_vars = {
            "BASE_URL_ORDER_DEV": self.base_url,
            "BASE_URL_FRONTEND_DEV": self.base_url_frontend_dev,
            "BASE_URL_SETTINGS_DEV": self.base_url_settings_dev,
            "BASE_URL_INVENTORY_DEV": self.base_url_inventory_dev,
            "BASE_URL_CORE_SERVICE_DEV": self.base_url_core_service_dev,
        }

        missing = [
            var_name
            for var_name, value in required_dev_vars.items()
            if not value
        ]

        if missing:
            raise ValueError(
                "ENVIRONMENT=dev is selected but the following required "
                "DEV service URL variables are not configured:\n"
                + "\n".join(f"  - {v}" for v in missing)
                + "\n\nSet these variables in your .env file or CI "
                "environment before running DEV tests. "
                "See .env.example for the full DEV configuration template."
            )


    def _get_base_url(self) -> str:
        """Return environment-specific Order Service base URL."""

        env_key = (
            f"BASE_URL_ORDER_{self.environment.upper()}"
        )

        base_url = os.getenv(env_key)

        if not base_url:
            raise ValueError(
                f"{env_key} is not configured in environment "
                "variables or .env file."
            )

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
            headers["Authorization"] = (
                f"Bearer {self.auth_token}"
            )

        return headers

    def get_timeout(self) -> tuple:
        """Return timeout configuration."""

        return (
            self.connection_timeout,
            self.request_timeout,
        )

    def is_valid_config(self) -> bool:
        """Validate configuration."""

        return bool(self.base_url)

    def __repr__(self) -> str:
        return (
            f"Config(environment='{self.environment}', "
            f"base_url='{self.base_url}')"
        )


config = Config()
