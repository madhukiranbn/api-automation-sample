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
        """Log API request details."""

        self.info(f"{method.upper()} Request | URL: {url}")

        if headers:
            safe_headers = {
                key: value
                for key, value in headers.items()
                if key.lower() not in [
                    "authorization",
                    "x-api-key",
                    "cookie",
                ]
            }

            self.debug(f"Headers: {safe_headers}")

        if payload:
            self.debug(f"Payload: {payload}")

    def log_response(
        self,
        response,
        duration: float = None,
    ) -> None:
        """Log API response details."""

        status_code = getattr(response, "status_code", "Unknown")
        url = getattr(response, "url", "Unknown")

        duration_text = (
            f" | Duration: {duration:.3f}s"
            if duration
            else ""
        )

        self.info(
            f"Response | Status Code: {status_code} | URL: {url}{duration_text}"
        )

        try:
            response_data = response.json()

            self.debug(f"Response JSON: {response_data}")

        except Exception:
            content = response.text[:500]

            self.debug(f"Response Content: {content}")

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