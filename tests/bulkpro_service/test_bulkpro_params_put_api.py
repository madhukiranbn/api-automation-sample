"""
Test cases for PUT BulkPro Config Params API.

Endpoint:
    PUT /api/settings/params/{paramName}

Base URL:
    config.base_url_settings_qa

Full API:
    https://pickpro-settings-service-qa.azurewebsites.net/api/settings/params/{paramName}

This is the current Swagger route on Settings Service and replaces the
legacy BulkPro proxy params route.

Setup chain:
    GET /api/settings/params -> capture a BulkPro tenant param entry
    PUT /api/settings/params/{paramName} -> update / restore

Important:
    Any test that changes an existing value must restore the original value
    before the test ends so QA environment data is not left modified.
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
    Return an authenticated Settings Service QA API client.

    The current /api/settings/params route is exposed by Settings Service QA,
    not by the legacy BulkPro frontend/proxy.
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
    GET /api/settings/params and return a BulkPro tenant param entry.

    PUT /api/settings/params/{paramName} requires an existing tenant override,
    so this fixture selects an entry whose appName is BulkPro.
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
        "No param entries found - cannot execute PUT test."
    )

    # Admin/InductionManager params may be global settings without
    # tenant overrides, so use a BulkPro tenant param for PUT tests.
    bulkpro_params = [
        param
        for param in json_data["data"]
        if param.get("appName") == "BulkPro"
    ]

    if not bulkpro_params:
        pytest.skip(
            "No BulkPro tenant override params found. "
            "PUT /api/settings/params/{paramName} requires a pre-existing "
            "tenant override."
        )

    # AUTOMATION FIX (2026-10-14): UpdateParamRequest.ParamValue has
    # [Required][MinLength(1)] — an empty string fails validation and returns
    # HTTP 400 VALIDATION_ERROR. The first BulkPro param in QA currently has
    # paramValue="" which caused all 4 positive PUT tests to fail.
    # Fix: skip params with empty paramValue and select the first one that
    # has a non-empty value. This does not modify QA data.
    params_with_value = [
        param
        for param in bulkpro_params
        if param.get("paramValue", "").strip()
    ]

    if not params_with_value:
        pytest.skip(
            "No BulkPro params with a non-empty paramValue found. "
            "PUT /api/settings/params/{paramName} requires paramValue with "
            "MinLength=1 (UpdateParamRequest validation). "
            "All BulkPro params currently have empty paramValue in QA. "
            "Provide at least one BulkPro param with a non-empty value to "
            "unblock these tests."
        )

    return params_with_value[0]


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


@pytest.mark.api
@pytest.mark.put
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("PUT /api/settings/params/{paramName}")
class TestPutBulkProParamsAPI:
    """Tests for PUT /api/settings/params/{paramName}."""

    # ----------------------------------------------------------------------- #
    # Positive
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
        Positive / Smoke: PUT using the current values returns 200.

        This is effectively a no-op update and does not intentionally change
        existing QA data.
        """
        param_name = first_param_entry["paramName"]
        payload = BulkProTestData.get_valid_update_param_payload(
            first_param_entry
        )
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
        Positive: Validate expected top-level response envelope fields.
        """
        param_name = first_param_entry["paramName"]
        payload = BulkProTestData.get_valid_update_param_payload(
            first_param_entry
        )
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
        Positive: Validate the successful PUT response data field.

        The current route may return the updated param object, while the
        legacy contract returned boolean True.
        """
        param_name = first_param_entry["paramName"]
        payload = BulkProTestData.get_valid_update_param_payload(
            first_param_entry
        )
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        response = bulkpro_client.put(endpoint, json=payload)

        ResponseValidator.validate_status_code(
            response,
            BulkProTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"] is not None, (
            f"Expected non-null data on success, got {json_data['data']!r}"
        )

        assert (
            json_data["data"] is True
            or isinstance(json_data["data"], dict)
        ), (
            "Expected data=True or an updated param object on success, "
            f"got {json_data['data']!r}"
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
        Positive: Change paramDescription, verify the change via GET,
        and always restore the original value.

        The finally block protects existing QA data even when verification
        fails.
        """
        param_name = first_param_entry["paramName"]
        original_descr = first_param_entry.get("paramDescription") or ""
        new_descr = f"{original_descr}_AUTO_TEST"
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(param_name)

        change_payload = (
            BulkProTestData.get_update_param_payload_with_changed_descr(
                first_param_entry,
                new_descr,
            )
        )

        put_response = bulkpro_client.put(endpoint, json=change_payload)

        ResponseValidator.validate_status_code(
            put_response,
            BulkProTestData.STATUS_OK,
        )

        put_json = ResponseValidator.validate_json_response(put_response)
        assert put_json["success"] is True

        try:
            get_response = bulkpro_client.get(
                BulkProTestData.ENDPOINT_BULKPRO_PARAMS
            )

            ResponseValidator.validate_status_code(
                get_response,
                BulkProTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            params = get_json["data"]

            updated_param = next(
                (
                    param
                    for param in params
                    if param["paramName"] == param_name
                ),
                None,
            )

            assert updated_param is not None, (
                f"Param '{param_name}' not found in GET response after PUT"
            )

            assert updated_param.get("paramDescription") == new_descr, (
                f"Expected paramDescription='{new_descr}', "
                f"got '{updated_param.get('paramDescription')}'"
            )

        finally:
            restore_payload = BulkProTestData.get_valid_update_param_payload(
                first_param_entry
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
        Negative: Use a randomly generated non-existing paramName.
        """
        non_existing_param_name = (
            f"NonExistingParam_{str(uuid4())[:8]}"
        )
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(
            non_existing_param_name
        )
        payload = BulkProTestData.get_valid_update_param_payload(
            first_param_entry
        )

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
        Negative: Send an empty JSON object as the request body.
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
        Negative: Send no request body.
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
        Security: Send PUT without an Authorization header.

        A non-existing paramName is used so the request cannot modify an
        existing QA param if authentication enforcement behaves unexpectedly.
        """
        client = APIClient(base_url=config.base_url_settings_qa)
        client.session.headers.pop("Authorization", None)

        non_existing_param_name = (
            f"NonExistingParam_{str(uuid4())[:8]}"
        )
        endpoint = BulkProTestData.get_bulkpro_param_endpoint(
            non_existing_param_name
        )
        payload = BulkProTestData.get_valid_update_param_payload(
            first_param_entry
        )

        try:
            response = client.put(endpoint, json=payload)

            ResponseValidator.validate_status_code(
                response,
                BulkProTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            client.close()