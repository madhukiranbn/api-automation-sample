"""
Response validation utilities for PickPro 2.0 API Automation Framework.
"""

import json
from typing import Any, List, Union

from jsonschema import ValidationError, validate

from utils.logger import get_logger

logger = get_logger(__name__)


class ResponseValidator:
    """Reusable API response validation methods."""

    @staticmethod
    def validate_status_code(
        response,
        expected_codes: Union[int, List[int]],
    ) -> None:
        if isinstance(expected_codes, int):
            expected_codes = [expected_codes]

        assert response.status_code in expected_codes, (
            f"Expected status code {expected_codes}, "
            f"but got {response.status_code}. "
            f"Response: {response.text[:500]}"
        )

        logger.info(f"Status code validated: {response.status_code}")

    @staticmethod
    def validate_response_time(
        response,
        max_time: float,
    ) -> None:
        response_time = response.elapsed.total_seconds()

        assert response_time <= max_time, (
            f"Response time {response_time:.3f}s exceeded limit {max_time}s"
        )

        logger.info(f"Response time validated: {response_time:.3f}s")

    @staticmethod
    def validate_content_type(
        response,
        expected_type: str,
    ) -> None:
        content_type = response.headers.get("content-type", "").lower()

        assert expected_type.lower() in content_type, (
            f"Expected content type '{expected_type}', "
            f"but got '{content_type}'"
        )

        logger.info(f"Content type validated: {content_type}")

    @staticmethod
    def validate_json_response(response) -> Any:
        try:
            json_data = response.json()

            logger.info("JSON response validated")

            return json_data

        except json.JSONDecodeError as exception:
            raise AssertionError(
                f"Response is not valid JSON: {exception}"
            )

    @staticmethod
    def validate_json_schema(
        response,
        schema: dict,
    ) -> None:
        json_data = ResponseValidator.validate_json_response(response)

        try:
            validate(instance=json_data, schema=schema)

            logger.info("JSON schema validated")

        except ValidationError as exception:
            raise AssertionError(
                f"JSON schema validation failed: {exception}"
            )

    @staticmethod
    def validate_field_exists(
        response,
        field_path: str,
    ) -> Any:
        json_data = ResponseValidator.validate_json_response(response)

        fields = field_path.split(".")
        current_data = json_data

        try:
            for field in fields:
                if isinstance(current_data, list):
                    current_data = current_data[int(field)]
                else:
                    current_data = current_data[field]

            logger.info(f"Field exists: {field_path}")

            return current_data

        except (KeyError, IndexError, TypeError, ValueError) as exception:
            raise AssertionError(
                f"Field '{field_path}' not found in response: {exception}"
            )

    @staticmethod
    def validate_field_value(
        response,
        field_path: str,
        expected_value: Any,
    ) -> None:
        actual_value = ResponseValidator.validate_field_exists(
            response,
            field_path,
        )

        assert actual_value == expected_value, (
            f"Field '{field_path}' expected value '{expected_value}', "
            f"but got '{actual_value}'"
        )

        logger.info(f"Field value validated: {field_path}")

    @staticmethod
    def validate_field_type(
        response,
        field_path: str,
        expected_type: type,
    ) -> None:
        actual_value = ResponseValidator.validate_field_exists(
            response,
            field_path,
        )

        assert isinstance(actual_value, expected_type), (
            f"Field '{field_path}' expected type "
            f"{expected_type.__name__}, "
            f"but got {type(actual_value).__name__}"
        )

        logger.info(f"Field type validated: {field_path}")

    @staticmethod
    def validate_array_length(
        response,
        field_path: str,
        expected_length: int,
    ) -> None:
        array_data = ResponseValidator.validate_field_exists(
            response,
            field_path,
        )

        assert isinstance(array_data, list), (
            f"Field '{field_path}' is not an array"
        )

        actual_length = len(array_data)

        assert actual_length == expected_length, (
            f"Array '{field_path}' expected length {expected_length}, "
            f"but got {actual_length}"
        )

        logger.info(f"Array length validated: {field_path}")

    @staticmethod
    def validate_headers_exist(
        response,
        required_headers: List[str],
    ) -> None:
        response_headers = {
            key.lower(): value
            for key, value in response.headers.items()
        }

        missing_headers = [
            header
            for header in required_headers
            if header.lower() not in response_headers
        ]

        assert not missing_headers, (
            f"Missing required headers: {missing_headers}"
        )

        logger.info(f"Headers validated: {required_headers}")

    @staticmethod
    def validate_no_sql_injection(response) -> None:
        sql_indicators = [
            "sql syntax",
            "mysql_fetch",
            "ora-00",
            "postgresql",
            "warning: mysql",
            "valid mysql result",
            "mysqlclient",
            "sql server",
            "syntax error",
        ]

        response_text = response.text.lower()

        found_indicators = [
            indicator
            for indicator in sql_indicators
            if indicator in response_text
        ]

        assert not found_indicators, (
            f"Possible SQL error details found in response: {found_indicators}"
        )

        logger.info("SQL error validation passed")