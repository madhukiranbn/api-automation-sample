"""
Unit tests for utils/validators.py.
"""

import json
from unittest.mock import MagicMock

import pytest

from utils.validators import ResponseValidator


def make_response(
    status_code=200,
    json_body=None,
    text="",
    content_type="application/json",
    elapsed_seconds=0.5,
    headers=None,
):
    """Create mock response object."""
    response = MagicMock()
    response.status_code = status_code
    response.text = text if text else json.dumps(json_body or {})
    response.headers = {"content-type": content_type, **(headers or {})}
    response.url = "https://test.example.com/endpoint"

    elapsed = MagicMock()
    elapsed.total_seconds.return_value = elapsed_seconds
    response.elapsed = elapsed

    if json_body is not None:
        response.json.return_value = json_body
    else:
        response.json.side_effect = json.JSONDecodeError("Invalid JSON", "", 0)

    return response


class TestValidateStatusCode:
    def test_passes_for_expected_status_code(self):
        response = make_response(status_code=200)

        ResponseValidator.validate_status_code(response, 200)

    def test_passes_for_expected_status_code_list(self):
        response = make_response(status_code=201)

        ResponseValidator.validate_status_code(response, [200, 201, 204])

    def test_fails_for_unexpected_status_code(self):
        response = make_response(status_code=500)

        with pytest.raises(AssertionError, match="Expected status code"):
            ResponseValidator.validate_status_code(response, 200)


class TestValidateResponseTime:
    def test_passes_when_response_time_is_within_limit(self):
        response = make_response(elapsed_seconds=1)

        ResponseValidator.validate_response_time(response, 5)

    def test_fails_when_response_time_exceeds_limit(self):
        response = make_response(elapsed_seconds=6)

        with pytest.raises(AssertionError, match="exceeded limit"):
            ResponseValidator.validate_response_time(response, 5)


class TestValidateContentType:
    def test_passes_for_expected_content_type(self):
        response = make_response(content_type="application/json; charset=utf-8")

        ResponseValidator.validate_content_type(response, "application/json")

    def test_fails_for_wrong_content_type(self):
        response = make_response(content_type="text/html")

        with pytest.raises(AssertionError, match="Expected content type"):
            ResponseValidator.validate_content_type(response, "application/json")


class TestValidateJsonResponse:
    def test_returns_json_data(self):
        data = {"success": True}

        response = make_response(json_body=data)

        result = ResponseValidator.validate_json_response(response)

        assert result == data

    def test_fails_for_invalid_json(self):
        response = make_response(json_body=None, text="invalid json")

        with pytest.raises(AssertionError, match="not valid JSON"):
            ResponseValidator.validate_json_response(response)


class TestValidateFieldExists:
    def test_passes_for_top_level_field(self):
        response = make_response(json_body={"id": 1})

        result = ResponseValidator.validate_field_exists(response, "id")

        assert result == 1

    def test_passes_for_nested_field(self):
        response = make_response(json_body={"data": {"name": "test"}})

        result = ResponseValidator.validate_field_exists(response, "data.name")

        assert result == "test"

    def test_passes_for_array_index(self):
        response = make_response(json_body={"items": ["first", "second"]})

        result = ResponseValidator.validate_field_exists(response, "items.0")

        assert result == "first"

    def test_fails_when_field_missing(self):
        response = make_response(json_body={"name": "test"})

        with pytest.raises(AssertionError, match="not found"):
            ResponseValidator.validate_field_exists(response, "id")


class TestValidateFieldValue:
    def test_passes_for_expected_value(self):
        response = make_response(json_body={"status": "active"})

        ResponseValidator.validate_field_value(response, "status", "active")

    def test_fails_for_wrong_value(self):
        response = make_response(json_body={"status": "inactive"})

        with pytest.raises(AssertionError, match="expected value"):
            ResponseValidator.validate_field_value(response, "status", "active")


class TestValidateFieldType:
    def test_passes_for_expected_type(self):
        response = make_response(json_body={"id": 1})

        ResponseValidator.validate_field_type(response, "id", int)

    def test_fails_for_wrong_type(self):
        response = make_response(json_body={"id": "1"})

        with pytest.raises(AssertionError, match="expected type"):
            ResponseValidator.validate_field_type(response, "id", int)


class TestValidateArrayLength:
    def test_passes_for_expected_array_length(self):
        response = make_response(json_body={"items": [1, 2, 3]})

        ResponseValidator.validate_array_length(response, "items", 3)

    def test_fails_for_wrong_array_length(self):
        response = make_response(json_body={"items": [1, 2]})

        with pytest.raises(AssertionError, match="expected length"):
            ResponseValidator.validate_array_length(response, "items", 3)


class TestValidateHeadersExist:
    def test_passes_when_headers_exist(self):
        response = make_response(headers={"X-Request-Id": "abc123"})

        ResponseValidator.validate_headers_exist(response, ["X-Request-Id"])

    def test_fails_when_header_missing(self):
        response = make_response(headers={"Content-Type": "application/json"})

        with pytest.raises(AssertionError, match="Missing required headers"):
            ResponseValidator.validate_headers_exist(response, ["X-Request-Id"])


class TestValidateNoSqlInjection:
    def test_passes_for_clean_response(self):
        response = make_response(text='{"success": true}')

        ResponseValidator.validate_no_sql_injection(response)

    def test_fails_when_sql_error_found(self):
        response = make_response(text="SQL syntax error near SELECT")

        with pytest.raises(AssertionError, match="SQL error details"):
            ResponseValidator.validate_no_sql_injection(response)