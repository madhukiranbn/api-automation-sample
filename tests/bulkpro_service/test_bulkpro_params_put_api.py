"""
Test cases for PUT BulkPro Config Params API.
PUT /api/settings/bulkpro/config/params/{paramName}

Base URL: config.base_url_bulkpro_qa
  (https://bulkpro-frontend-qa.azurewebsites.net/settings-api)

Full URL resolved:
  https://bulkpro-frontend-qa.azurewebsites.net/settings-api/settings/bulkpro/config/params/{paramName}

Replaces legacy PARAMUPD operation.

Request body (UpdateBulkProParamRequest — from cURL PARAMUPD):
  {
    "paramName":  "string",
    "paramDescr": "string",
    "paramValue": "string",
    "appName":    "string"
  }

Response (BooleanApiResponse):
  {
    "success":   true,
    "data":      true,
    "message":   "string",
    "errorCode": null
  }

Setup chain:
  GET /api/settings/bulkpro/config/params → capture first param entry
  PUT /api/settings/bulkpro/config/params/{paramName} → update / restore

Key behaviours:
  - Returns 200 with data=true on success.
  - Returns 404 if paramName does not exist.
  - Returns 400/422 on invalid/empty payload.
  - Returns 401/403 when unauthenticated.

IMPORTANT — Data Integrity:
  Any test that changes a field value MUST restore the original value
  before the test ends, so QA environment data is never left in a
  modified state.
"""

from uuid import uuid4

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_test_data import BulkProTestData
from utils.validators import ResponseValidator


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="function")
def bulkpro_client() -> APIClient:
    """
    Authenticated Settings Service API client.
    ROUTE_MIGRATION: /api/settings/params is on base_url_settings_qa
    (not base_url_bulkpro_qa which was the legacy proxy route).
    """
    client = APIClient(base_url=config.base_url_settings_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


@pytest.fixture(scope="function")
def first_param_entry(bulkpro_client) -> dict:
    """
    GET /api/settings/params and return the first BulkPro param entry.
    Used as setup for PUT tests — captures paramName and all fields.

    ROUTE_MIGRATION: migrated from /api/settings/bulkpro/config/params to
    /api/settings/params (current Swagger route on Settings Service).

    CONTRACT_CLARIFICATION: PUT /api/settings/params/{paramName} only works
    for tenant overrides (params created via POST). We must pick a BulkPro
    param (appName=BulkPro) which has tenant overrides, not Admin/InductionManager
    params which are global settings without tenant overrides.
    """
    response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

    ResponseValidator.validate_status_code(
        response,
        BulkProTestData.STATUS_OK,
    )

    json_data = ResponseValidator.validate_json_response(response)

    assert json_data["success"] is True
    assert isinstance(json_data["data"], list)
    assert len(json_data["data"]) > 0, (
        "No param entries found — cannot run PUT tests"
    )

    # Filter for BulkPro params — these are tenant overrides that support PUT.
    # Admin/InductionManager params are global settings without tenant overrides.
    bulkpro_params = [
        p for p in json_data["data"]
        if p.get("appName") == "BulkPro"
    ]

    if not bulkpro_params:
        pytest.skip(
            "No BulkPro tenant override params found. "
            "PUT /api/settings/params/{paramName} requires a pre-existing "
            "tenant override. Run the POST tests first to create BulkPro params."
        )

    return bulkpro_params[0]


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


@pytest.mark.api
@pytest.mark.put
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("PUT /api/settings/bulkpro/config/params/{paramName}")
class TestPutBulkProParamsAPI:
    """Tests for PUT /api/settings/bulkpro/config/params/{paramName}."""

    # ----------------------------------------------------------------------- #
    # Positive — happy path
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_param_returns_success(
        self,
        bulkpro_client,
        first_param_entry,
        performance_threshold_standard,
    ):
        """
        Positive / Smoke: PUT with current values (no-op update) returns 200.
        Uses values captured from GET so no real data is changed.
        """
        param_name = first_param_entry["paramName"]
        payload = BulkProTestData.get_valid_update_param_payload(first_param_entry)
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["errorCode"] is None

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_param_response_structure(
        self,
        bulkpro_client,
        first_param_entry,
    ):
        """
        Positive: Validate all expected top-level envelope fields are present
        in the PUT response: success, data, message, errorCode.
        """
        param_name = first_param_entry["paramName"]
        payload = BulkProTestData.get_valid_update_param_payload(first_param_entry)
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        for field in BulkProTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected field '{field}' missing from PUT response"
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_param_data_field_is_true(
        self,
        bulkpro_client,
        first_param_entry,
    ):
        """
        Positive: On a successful update the data field must be boolean True.
        """
        param_name = first_param_entry["paramName"]
        payload = BulkProTestData.get_valid_update_param_payload(first_param_entry)
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        # STALE_CONTRACT_EXPECTATION fix: the new /api/settings/params route
        # returns the updated param object in data (not True like the legacy route).
        assert json_data["data"] is not None, (
            f"Expected non-null data on success, got {json_data['data']!r}"
        )
        # data is either True (legacy) or a dict with the updated param (new route)
        assert json_data["data"] is True or isinstance(json_data["data"], dict), (
            f"Expected data=True or dict on success, got {json_data['data']!r}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_bulkpro_param_update_persists_via_get(
        self,
        bulkpro_client,
        first_param_entry,
    ):
        """
        Positive: Change paramDescr → verify GET reflects the update →
        restore original value.

        This test always restores the original paramDescr even if the
        assertion fails, to keep QA data intact.
        """
        param_name = first_param_entry["paramName"]
        # STALE_CONTRACT_EXPECTATION fix: field is now 'paramDescription' (not 'paramDescr')
        # after migration from /api/settings/bulkpro/config/params to /api/settings/params
        original_descr = first_param_entry.get("paramDescription") or ""
        new_descr = f"{original_descr}_AUTO_TEST"
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        # --- Step 1: PUT with changed description ---
        change_payload = BulkProTestData.get_update_param_payload_with_changed_descr(
            first_param_entry,
            new_descr,
        )

        put_response = bulkpro_client.put(endpoint, json=change_payload)

        ResponseValidator.validate_status_code(
            put_response,
            BulkProTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(put_response)
        assert put_json["success"] is True

        try:
            # --- Step 2: GET and verify the change was persisted ---
            get_response = bulkpro_client.get(BulkProTestData.ENDPOINT_BULKPRO_PARAMS)

            ResponseValidator.validate_status_code(
                get_response,
                BulkProTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            params = get_json["data"]

            updated_param = next(
                (p for p in params if p["paramName"] == param_name),
                None,
            )

            assert updated_param is not None, (
                f"Param '{param_name}' not found in GET response after PUT"
            )
            # STALE_CONTRACT_EXPECTATION fix: field is now 'paramDescription'
            assert updated_param.get("paramDescription") == new_descr, (
                f"Expected paramDescription='{new_descr}', "
                f"got '{updated_param.get('paramDescription')}'"
            )

        finally:
            # --- Step 3: Always restore original value ---
            restore_payload = BulkProTestData.get_valid_update_param_payload(
                first_param_entry,
            )
            bulkpro_client.put(endpoint, json=restore_payload)

    # ----------------------------------------------------------------------- #
    # Negative
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulkpro_param_with_non_existing_param_name_returns_error(
        self,
        bulkpro_client,
        first_param_entry,
    ):
        """
        Negative: Use a randomly generated string as paramName.
        Expects 404 (not found) since no such param exists.
        """
        non_existing_param_name = f"NonExistingParam_{str(uuid4())[:8]}"
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(non_existing_param_name)
        payload = BulkProTestData.get_valid_update_param_payload(first_param_entry)

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulkpro_param_with_empty_payload_returns_error(
        self,
        bulkpro_client,
        first_param_entry,
    ):
        """
        Negative: Send an empty JSON object {} as the request body.
        Expects 400/422 — required fields are missing.
        """
        param_name = first_param_entry["paramName"]
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        response = bulkpro_client.put(endpoint, json={})

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_bulkpro_param_with_no_body_returns_error(
        self,
        bulkpro_client,
        first_param_entry,
    ):
        """
        Negative: Send no request body at all.
        Expects 400/415/422 — body is required.
        """
        param_name = first_param_entry["paramName"]
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        response = bulkpro_client.put(endpoint, json=None)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.EXPECTED_DELETE_ERROR_STATUS_CODES,
        )

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_bulkpro_param_without_auth_returns_401(
        self,
        first_param_entry,
    ):
        """
        Security: Send PUT with no Authorization header.
        Expects 401 Unauthorized or 403 Forbidden.
        Uses a non-existing paramName to avoid accidentally modifying data.
        """
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        non_existing_param_name = f"NonExistingParam_{str(uuid4())[:8]}"
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(non_existing_param_name)
        payload = BulkProTestData.get_valid_update_param_payload(first_param_entry)

        try:
            response = client.put(endpoint, json=payload)

            ResponseValidator.validate_status_code(
                response,
                BulkProTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()
