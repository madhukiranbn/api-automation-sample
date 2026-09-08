"""
Test cases for System Company Info APIs.
"""

import pytest
from datetime import time

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.system_company_info_test_data import (
    SystemCompanyInfoTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()

def normalize_time_value(value: str) -> time:
    """
    Convert supported time strings into a datetime.time object.

    Examples:
        "10:00" -> 10:00:00
        "10:00:00" -> 10:00:00
        "10:00:00.0000000" -> 10:00:00
    """
    assert isinstance(value, str), (
        f"Expected a time string, got {type(value).__name__}."
    )

    value_without_fraction = value.split(".")[0]
    parts = value_without_fraction.split(":")

    if len(parts) == 2:
        hour, minute = map(int, parts)
        second = 0
    elif len(parts) == 3:
        hour, minute, second = map(int, parts)
    else:
        raise ValueError(f"Unsupported time format: {value!r}")

    return time(
        hour=hour,
        minute=minute,
        second=second,
    )

class TestSystemCompanyInfoAPI:
    """Tests for GET/PUT /api/settings/system/company-info."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_company_info_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert "data" in json_data
        assert json_data["message"] is None
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_company_info_response_structure(
        self,
        settings_client,
    ):
        response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in SystemCompanyInfoTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

        company_info = json_data["data"]

        expected_fields = [
            "companyName",
            "address1",
            "city",
            "state",
            "earlyBreakTime",
            "earlyBreakDuration",
            "midBreakTime",
            "midBreakDuration",
            "lateBreakTime",
            "lateBreakDuration",
        ]

        for field in expected_fields:
            assert field in company_info

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_company_info_returns_200(
        self,
        settings_client,
        performance_threshold_fast,
    ):
        payload = SystemCompanyInfoTestData.VALID_COMPANY_INFO_PAYLOAD

        response = settings_client.put(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_fast,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == "Company information updated successfully."
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    def test_update_company_info_and_verify_using_get(
        self,
        settings_client,
    ):
        payload = SystemCompanyInfoTestData.VALID_COMPANY_INFO_PAYLOAD

        put_response = settings_client.put(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(
            put_response,
        )

        assert put_json.get("success") is True, (
            f"Expected PUT success=True. Response: {put_json}"
        )

        get_response = settings_client.get(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
        )

        ResponseValidator.validate_status_code(
            get_response,
            SystemCompanyInfoTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(
            get_response,
        )

        assert get_json.get("success") is True
        assert isinstance(get_json.get("data"), dict)

        company_info = get_json["data"]

        assert company_info["companyName"] == payload["companyName"]
        assert company_info["address1"] == payload["address1"]
        assert company_info["city"] == payload["city"]
        assert company_info["state"] == payload["state"]

        assert normalize_time_value(
            company_info["earlyBreakTime"]
        ) == normalize_time_value(
            payload["earlyBreakTime"]
        ), (
            "earlyBreakTime does not match after normalization. "
            f"Expected {payload['earlyBreakTime']!r}, "
            f"got {company_info['earlyBreakTime']!r}."
        )

        assert (
            company_info["earlyBreakDuration"]
            == payload["earlyBreakDuration"]
        )

        assert normalize_time_value(
            company_info["midBreakTime"]
        ) == normalize_time_value(
            payload["midBreakTime"]
        ), (
            "midBreakTime does not match after normalization. "
            f"Expected {payload['midBreakTime']!r}, "
            f"got {company_info['midBreakTime']!r}."
        )

        assert (
            company_info["midBreakDuration"]
            == payload["midBreakDuration"]
        )

        assert normalize_time_value(
            company_info["lateBreakTime"]
        ) == normalize_time_value(
            payload["lateBreakTime"]
        ), (
            "lateBreakTime does not match after normalization. "
            f"Expected {payload['lateBreakTime']!r}, "
            f"got {company_info['lateBreakTime']!r}."
        )

        assert (
            company_info["lateBreakDuration"]
            == payload["lateBreakDuration"]
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_company_info_with_empty_payload_returns_expected_response(
        self,
        settings_client,
    ):
        response = settings_client.put(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                SystemCompanyInfoTestData.STATUS_OK,
                SystemCompanyInfoTestData.STATUS_BAD_REQUEST,
                422,
                SystemCompanyInfoTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_company_info_with_no_body_returns_400(
        self,
        settings_client,
    ):
        response = settings_client.put(
            SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                SystemCompanyInfoTestData.STATUS_BAD_REQUEST,
                415,
                422,
            ],
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_company_info_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    SystemCompanyInfoTestData.STATUS_UNAUTHORIZED,
                    SystemCompanyInfoTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_company_info_without_auth_returns_401(self):
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = SystemCompanyInfoTestData.VALID_COMPANY_INFO_PAYLOAD

        try:
            response = client.put(
                SystemCompanyInfoTestData.ENDPOINT_COMPANY_INFO,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    SystemCompanyInfoTestData.STATUS_UNAUTHORIZED,
                    SystemCompanyInfoTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()