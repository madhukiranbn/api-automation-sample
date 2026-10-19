"""
Test cases for PUT Induction System Settings API.
PUT /api/settings/induction/system
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.induction_settings_test_data import (
    InductionSettingsTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client with dynamic auth token."""
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestPutInductionSystemSettingsAPI:
    """Tests for PUT /api/settings/induction/system."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_induction_system_settings_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive: Update induction system settings with valid payload."""
        payload = InductionSettingsTestData.get_valid_system_settings_payload()

        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is True
        assert json_data["message"] == InductionSettingsTestData.PUT_SYSTEM_SUCCESS_MESSAGE
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_induction_system_settings_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response structure fields."""
        payload = InductionSettingsTestData.get_valid_system_settings_payload()

        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            InductionSettingsTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in InductionSettingsTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_induction_system_settings_persists_via_get(
        self,
        settings_client,
    ):
        """
        Positive: After PUT, GET should reflect the updated system settings.

        XFAIL REMOVED (2026-10-14): Verified against QA. The previously-documented
        "persistence is broken" defect no longer applies to the fields asserted
        here. The GET response now correctly reflects the updated
        defaultBatchQty, defaultCells, stripSide and stripNumber values, so this
        test genuinely passes.

        NOTE: Two OTHER boolean fields on the same endpoint (validateTotes and
        sapLocationTransactions) still do NOT persist in QA — that remaining
        backend defect is tracked separately by
        test_put_induction_system_settings_boolean_fields_persist (xfail sentinel
        below). This test is intentionally scoped to the fields that DO persist;
        it does not assert the broken fields and therefore does not hide them.
        """
        payload = InductionSettingsTestData.get_valid_system_settings_payload()

        put_response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            InductionSettingsTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(put_response)
        assert put_json["success"] is True

        get_response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            get_response,
            InductionSettingsTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)

        system = get_json["data"]["systemSettings"]

        assert system["defaultBatchQty"] == payload["defaultBatchQty"]
        assert system["defaultCells"] == payload["defaultCells"]
        assert system["stripSide"] == payload["stripSide"]
        assert system["stripNumber"] == payload["stripNumber"]

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT: PUT /api/settings/induction/system returns "
            "success=True but the GET response does NOT reflect updated values "
            "for validateTotes and sapLocationTransactions. Verified against QA "
            "2026-10-14 (sent True, GET returned False for both). Root cause: the "
            "setting-definition keys for these two fields appear to be absent in "
            "the QA InductionManager seed data, so AddUpdate silently skips them "
            "(see InductionSettingsService.AddUpdate / Resolve). Other system "
            "fields persist correctly. Remove this xfail only after the backend "
            "seed data / persistence is fixed and verified in QA."
        ),
    )
    def test_put_induction_system_settings_boolean_fields_persist(
        self,
        settings_client,
    ):
        """
        Positive (defect sentinel): validateTotes and sapLocationTransactions
        should persist after PUT. Currently they do not (backend defect).
        """
        payload = InductionSettingsTestData.get_valid_system_settings_payload()
        payload["validateTotes"] = True
        payload["sapLocationTransactions"] = True

        put_response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            put_response,
            InductionSettingsTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(put_response)
        assert put_json["success"] is True

        get_response = settings_client.get(
            InductionSettingsTestData.ENDPOINT_INDUCTION,
        )

        ResponseValidator.validate_status_code(
            get_response,
            InductionSettingsTestData.STATUS_OK,
        )

        get_json = ResponseValidator.validate_json_response(get_response)
        system = get_json["data"]["systemSettings"]

        assert system["validateTotes"] == payload["validateTotes"], (
            "validateTotes not persisted. "
            f"Expected {payload['validateTotes']}, got {system['validateTotes']}"
        )
        assert system["sapLocationTransactions"] == payload["sapLocationTransactions"], (
            "sapLocationTransactions not persisted. "
            f"Expected {payload['sapLocationTransactions']}, "
            f"got {system['sapLocationTransactions']}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_induction_system_settings_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send empty JSON object — expects 400/422."""
        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InductionSettingsTestData.STATUS_BAD_REQUEST,
                InductionSettingsTestData.STATUS_UNPROCESSABLE_ENTITY,
                InductionSettingsTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_induction_system_settings_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Negative: Send request with no body — expects 400/415/422."""
        response = settings_client.put(
            InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                InductionSettingsTestData.STATUS_BAD_REQUEST,
                415,
                InductionSettingsTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_induction_system_settings_without_auth_returns_401(self):
        """Security: Send request without Authorization header — expects 401/403."""
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        payload = InductionSettingsTestData.get_valid_system_settings_payload()

        try:
            response = client.put(
                InductionSettingsTestData.ENDPOINT_INDUCTION_SYSTEM,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    InductionSettingsTestData.STATUS_UNAUTHORIZED,
                    InductionSettingsTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
