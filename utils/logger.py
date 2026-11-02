"""
Logging utility for PickPro 2.0 API Automation Framework.
"""

import logging
from datetime import datetime
from pathlib import Path

import colorlog

from config.settings import config


class Logger:
    """Centralized logging utility."""

    _SENSITIVE_FIELDS = {
        "password",
        "client_secret",
        "access_token",
        "refresh_token",
        "id_token",
        "authorization",
        "proxy-authorization",
        "x-api-key",
        "api_key",
        "x-auth-token",
        "token",
        "cookie",
        "set-cookie",
        "username",
        "client_id",
        "wsid",
    }

    @classmethod
    def _mask_sensitive_data(cls, value):
        """Mask sensitive fields before logging."""

        if isinstance(value, dict):
            return {
                key: (
                    "***MASKED***"
                    if str(key).lower() in cls._SENSITIVE_FIELDS
                    else cls._mask_sensitive_data(item)
                )
                for key, item in value.items()
            }

        if isinstance(value, (list, tuple)):
            masked = [
                cls._mask_sensitive_data(item)
                for item in value
            ]
            return tuple(masked) if isinstance(value, tuple) else masked

        return value

    def __init__(self, name: str = __name__):
        self.name = name
        self.logger = logging.getLogger(name)

        self._setup_logger()

    def _setup_logger(self) -> None:
        """Configure logger handlers and formatters."""

        if self.logger.handlers:
            return

        self.logger.setLevel(
            getattr(logging, config.log_level, logging.INFO)
        )

        self.logger.propagate = False

        console_handler = colorlog.StreamHandler()

        console_formatter = colorlog.ColoredFormatter(
            "%(log_color)s%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            log_colors={
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "red,bg_white",
            },
        )

        console_handler.setFormatter(console_formatter)

        self.logger.addHandler(console_handler)

        if config.log_to_file:
            self._setup_file_handler()

    def _setup_file_handler(self) -> None:
        """Configure file handler."""

        log_directory = Path("logs")
        log_directory.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        log_file = log_directory / f"test_run_{timestamp}.log"

        file_handler = logging.FileHandler(
            log_file,
            encoding="utf-8",
        )

        file_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(filename)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler.setFormatter(file_formatter)

        self.logger.addHandler(file_handler)

    def debug(self, message: str, **kwargs) -> None:
        self.logger.debug(message, **kwargs)

    def info(self, message: str, **kwargs) -> None:
        self.logger.info(message, **kwargs)

    def warning(self, message: str, **kwargs) -> None:
        self.logger.warning(message, **kwargs)

    def error(self, message: str, **kwargs) -> None:
        self.logger.error(message, **kwargs)

    def critical(self, message: str, **kwargs) -> None:
        self.logger.critical(message, **kwargs)

    def log_request(
        self,
        method: str,
        url: str,
        headers: dict = None,
        payload: dict = None,
    ) -> None:
        """Log request metadata without exposing credentials."""

        from urllib.parse import urlsplit, urlunsplit

        parsed = urlsplit(url)

        # Exclude query strings because they may contain secrets.
        safe_url = urlunsplit((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            "",
            "",
        ))

        self.info(
            f"{method.upper()} Request | URL: {safe_url}"
        )

        if headers:
            safe_headers = self._mask_sensitive_data(headers)
            self.info(f"Headers: {safe_headers}")

        if payload is not None:
            # Avoid logging arbitrary bodies containing secrets.
            if isinstance(payload, (dict, list, tuple)):
                safe_payload = self._mask_sensitive_data(payload)
                self.info(f"Payload: {safe_payload}")
            else:
                self.info("Payload: [REDACTED]")

    def log_response(
        self,
        response,
        duration: float = None,
    ) -> None:
        """Log response metadata without exposing sensitive bodies."""

        from urllib.parse import urlsplit, urlunsplit

        status_code = getattr(
            response,
            "status_code",
            "Unknown"
        )

        url = getattr(response, "url", "Unknown")

        parsed = urlsplit(str(url))

        safe_url = urlunsplit((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            "",
            "",
        ))

        duration_text = (
            f" | Duration: {duration:.3f}s"
            if duration is not None
            else ""
        )

        self.info(
            f"Response | Status Code: {status_code} "
            f"| URL: {safe_url}{duration_text}"
        )

        # Never log arbitrary response bodies.
        # OAuth responses can contain access/refresh tokens.
        self.info("Response Body: [REDACTED]")

    def log_test_result(
        self,
        test_name: str,
        result: str,
        duration: float = None,
    ) -> None:
        """Log test execution result."""

        duration_text = (
            f" | Duration: {duration:.3f}s"
            if duration
            else ""
        )

        result = result.upper()

        if result == "PASSED":
            self.info(f"[PASS] {test_name}{duration_text}")

        elif result == "FAILED":
            self.error(f"[FAIL] {test_name}{duration_text}")

        else:
            self.warning(f"[SKIP] {test_name}{duration_text}")


def get_logger(name: str = None) -> Logger:
    """Return framework logger instance."""
    return Logger(name or __name__)