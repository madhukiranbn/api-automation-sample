"""
Unit tests for config/settings.py.
"""

from unittest.mock import patch

import pytest


def make_config(env_vars: dict):
    """Create Config instance with mocked environment variables."""
    test_env = dict(env_vars)

    if test_env.get("ENVIRONMENT") == "dev":
        test_env.setdefault(
            "BASE_URL_ORDER_DEV",
            "https://dev.example.com",
        )

    with patch.dict("os.environ", test_env, clear=True):
        from config.settings import Config

        return Config()


class TestGetBaseUrl:
    """Tests for base URL resolution."""

    def test_dev_environment_uses_dev_url(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "BASE_URL_ORDER_DEV": "https://dev.example.com",
            }
        )

        assert cfg.base_url == "https://dev.example.com"

    def test_qa_environment_uses_qa_url(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "qa",
                "BASE_URL_ORDER_QA": "https://qa.example.com",
            }
        )

        assert cfg.base_url == "https://qa.example.com"

    def test_staging_environment_uses_staging_url(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "staging",
                "BASE_URL_ORDER_STAGING": "https://staging.example.com",
            }
        )

        assert cfg.base_url == "https://staging.example.com"

    def test_prod_environment_uses_prod_url(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "prod",
                "BASE_URL_ORDER_PROD": "https://prod.example.com",
            }
        )

        assert cfg.base_url == "https://prod.example.com"

    def test_staging_environment_raises_error_when_missing_url(self):
        with pytest.raises(
            ValueError,
            match="BASE_URL_ORDER_STAGING is not configured",
        ):
            make_config({"ENVIRONMENT": "staging"})

    def test_prod_environment_raises_error_when_missing_url(self):
        with pytest.raises(
            ValueError,
            match="BASE_URL_ORDER_PROD is not configured",
        ):
            make_config({"ENVIRONMENT": "prod"})

    def test_unknown_environment_raises_error(self):
        with pytest.raises(ValueError):
            make_config({"ENVIRONMENT": "unknown"})


class TestHeaders:
    """Tests for request headers."""

    def test_default_headers_exist(self):
        cfg = make_config({"ENVIRONMENT": "dev"})

        headers = cfg.get_headers()

        assert headers["Content-Type"] == "application/json"
        assert headers["Accept"] == "application/json"

    def test_api_key_header_added(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "API_KEY": "sample-api-key",
            }
        )

        headers = cfg.get_headers()

        assert headers["X-API-Key"] == "sample-api-key"

    def test_auth_token_header_added(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "AUTH_TOKEN": "sample-token",
            }
        )

        headers = cfg.get_headers()

        assert (
            headers["Authorization"]
            == "Bearer sample-token"
        )


class TestTimeouts:
    """Tests for timeout configuration."""

    def test_default_timeout_values(self):
        cfg = make_config({"ENVIRONMENT": "dev"})

        assert cfg.get_timeout() == (10, 30)

    def test_custom_timeout_values(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "CONNECTION_TIMEOUT": "5",
                "REQUEST_TIMEOUT": "20",
            }
        )

        assert cfg.get_timeout() == (5, 20)


class TestPerformanceThresholds:
    """Tests for performance threshold configuration."""

    def test_default_thresholds(self):
        cfg = make_config({"ENVIRONMENT": "dev"})

        assert cfg.response_time_fast == 5.0
        assert cfg.response_time_standard == 10.0
        assert cfg.response_time_slow == 30.0

    def test_custom_thresholds(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "RESPONSE_TIME_FAST": "2",
                "RESPONSE_TIME_STANDARD": "8",
                "RESPONSE_TIME_SLOW": "60",
            }
        )

        assert cfg.response_time_fast == 2.0
        assert cfg.response_time_standard == 8.0
        assert cfg.response_time_slow == 60.0


class TestRetryConfiguration:
    """Tests for retry configuration."""

    def test_default_retry_values(self):
        cfg = make_config({"ENVIRONMENT": "dev"})

        assert cfg.retry_total == 3
        assert cfg.retry_backoff_factor == 1.0

    def test_custom_retry_values(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "RETRY_TOTAL": "5",
                "RETRY_BACKOFF_FACTOR": "2",
            }
        )

        assert cfg.retry_total == 5
        assert cfg.retry_backoff_factor == 2.0


class TestConfigValidation:
    """Tests for config validation."""

    def test_valid_config_returns_true(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "BASE_URL_ORDER_DEV": "https://dev.example.com",
            }
        )

        assert cfg.is_valid_config() is True


class TestStringRepresentation:
    """Tests for config string representation."""

    def test_string_representation_contains_environment(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "BASE_URL_ORDER_DEV": "https://dev.example.com",
            }
        )

        config_string = str(cfg)

        assert "dev" in config_string
        assert "https://dev.example.com" in config_string

    def test_string_representation_does_not_expose_secrets(self):
        cfg = make_config(
            {
                "ENVIRONMENT": "dev",
                "AUTH_TOKEN": "secret-token",
                "API_KEY": "secret-api-key",
            }
        )

        config_string = str(cfg)

        assert "secret-token" not in config_string
        assert "secret-api-key" not in config_string
