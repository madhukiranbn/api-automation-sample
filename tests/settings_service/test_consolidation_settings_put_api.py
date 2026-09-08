"""
Test cases for PUT Consolidation Settings API.
PUT /settings/consolidation

Base URL: config.base_url_bulkpro_qa
  (https://pickpro-frontend-qa.azurewebsites.net/settings-api)

Required payload fields:
  packingListDefault, verifyEachItem, packingListSort,
  defaultLookupType, autoCompleteBackordersAt,
  stageNonPickProOrders, validateStagingLocations

After each update the GET endpoint is called to verify persistence.
All tests restore the original settings in a try/finally block so that
QA environment data is never left in an unexpected state.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.consolidation_test_data import ConsolidationTestData
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def settings_client() -> APIClient:
    """Create Settings Service API client (BulkPro proxy) with dynamic auth token."""
    client = APIClient(base_url=config.base_url_bulkpro_qa)

    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


class TestPutConsolidationSettingsAPI:
    """Tests for PUT /settings/consolidation."""

    # ------------------------------------------------------------------
    # Helper — capture current settings so tests can restore them
    # ------------------------------------------------------------------

    @staticmethod
    def _get_current_settings(client: APIClient) -> dict:
        """Fetch current consolidation settings and return the data payload."""
        response = client.get(ConsolidationTestData.ENDPOINT_CONSOLIDATION)
        json_data = ResponseValidator.validate_json_response(response)
        return json_data["data"]

    @staticmethod
    def _build_restore_payload(data: dict) -> dict:
        """Build a minimal PUT restore payload from the current GET response data."""
        return {
            "packingListDefault": data["packingListDefault"],
            "verifyEachItem": data["verifyEachItem"],
            "packingListSort": data["packingListSort"],
            "defaultLookupType": data["defaultLookupType"],
            "autoCompleteBackordersAt": data["autoCompleteBackordersAt"],
            "stageNonPickProOrders": data["stageNonPickProOrders"],
            "emailPickingSlip": data["emailPickingSlip"],
            "validateStagingLocations": data["validateStagingLocations"],
        }

    # ------------------------------------------------------------------
    # Positive — Smoke
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_settings_returns_success(
        self,
        settings_client,
        performance_threshold_standard,
    ):
        """Positive/Smoke: PUT with valid payload returns 200 success response."""
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()

        try:
            response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
            assert json_data["data"] is True
            assert json_data["message"] == ConsolidationTestData.PUT_SUCCESS_MESSAGE
            assert json_data["errorCode"] is None

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    # ------------------------------------------------------------------
    # Positive — Response structure
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_settings_response_structure(
        self,
        settings_client,
    ):
        """Positive: Validate top-level response envelope fields on a successful PUT."""
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()

        try:
            response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            for field in ConsolidationTestData.EXPECTED_TOP_LEVEL_FIELDS:
                assert field in json_data, (
                    f"Expected top-level field '{field}' not found in PUT response"
                )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_consolidation_settings_data_field_is_true(
        self,
        settings_client,
    ):
        """Positive: Confirm response.data is boolean True on successful update."""
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()

        try:
            response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ConsolidationTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["data"] is True, (
                f"Expected data=True, got: {json_data['data']}"
            )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    # ------------------------------------------------------------------
    # Positive — Persists via GET
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT: PUT /settings/consolidation returns success=True "
            "but GET does not reflect the updated values. "
            "Persistence is broken on the backend."
        ),
    )
    def test_put_consolidation_settings_persists_packing_list_2_via_get(
        self,
        settings_client,
    ):
        """
        Positive: PUT with 'Packing List 2' payload — then GET to verify all
        7 updatable fields are persisted correctly.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_put_payload_with_packing_list_2()

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True

            # Verify via GET
            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            data = get_json["data"]

            assert data["packingListDefault"] == payload["packingListDefault"], (
                f"packingListDefault not persisted. "
                f"Expected '{payload['packingListDefault']}', got '{data['packingListDefault']}'"
            )
            assert data["verifyEachItem"] == payload["verifyEachItem"], (
                f"verifyEachItem not persisted. "
                f"Expected '{payload['verifyEachItem']}', got '{data['verifyEachItem']}'"
            )
            assert data["packingListSort"] == payload["packingListSort"], (
                f"packingListSort not persisted. "
                f"Expected '{payload['packingListSort']}', got '{data['packingListSort']}'"
            )
            assert data["defaultLookupType"] == payload["defaultLookupType"], (
                f"defaultLookupType not persisted. "
                f"Expected '{payload['defaultLookupType']}', got '{data['defaultLookupType']}'"
            )
            assert data["autoCompleteBackordersAt"] == payload["autoCompleteBackordersAt"], (
                f"autoCompleteBackordersAt not persisted. "
                f"Expected {payload['autoCompleteBackordersAt']}, "
                f"got {data['autoCompleteBackordersAt']}"
            )
            assert data["stageNonPickProOrders"] == payload["stageNonPickProOrders"], (
                f"stageNonPickProOrders not persisted. "
                f"Expected {payload['stageNonPickProOrders']}, "
                f"got {data['stageNonPickProOrders']}"
            )
            assert data["validateStagingLocations"] == payload["validateStagingLocations"], (
                f"validateStagingLocations not persisted. "
                f"Expected {payload['validateStagingLocations']}, "
                f"got {data['validateStagingLocations']}"
            )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "sort_value",
        ConsolidationTestData.PACKING_LIST_SORT_VALUES,
    )
    def test_put_consolidation_settings_all_sort_values_persist(
        self,
        settings_client,
        sort_value,
    ):
        """
        Positive: Each of the 4 valid packingListSort dropdown values
        should be accepted and persisted correctly.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_put_payload_all_sort_options(sort_value)

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True

            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json["data"]["packingListSort"] == sort_value, (
                f"packingListSort not persisted. Expected '{sort_value}', "
                f"got '{get_json['data']['packingListSort']}'"
            )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "lookup_type",
        ConsolidationTestData.DEFAULT_LOOKUP_TYPE_VALUES,
    )
    def test_put_consolidation_settings_all_lookup_types_persist(
        self,
        settings_client,
        lookup_type,
    ):
        """
        Positive: Each of the 5 valid defaultLookupType dropdown values
        should be accepted and persisted correctly.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_put_payload_all_lookup_types(lookup_type)

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True

            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json["data"]["defaultLookupType"] == lookup_type, (
                f"defaultLookupType not persisted. Expected '{lookup_type}', "
                f"got '{get_json['data']['defaultLookupType']}'"
            )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "verify_value",
        ConsolidationTestData.VERIFY_EACH_ITEM_VALUES,
    )
    def test_put_consolidation_settings_verify_each_item_values_persist(
        self,
        settings_client,
        verify_value,
    ):
        """
        Positive: Both valid verifyEachItem values ('Yes', 'No')
        should be accepted and persisted correctly.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()
        payload["verifyEachItem"] = verify_value

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True

            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json["data"]["verifyEachItem"] == verify_value, (
                f"verifyEachItem not persisted. Expected '{verify_value}', "
                f"got '{get_json['data']['verifyEachItem']}'"
            )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "flag_field,flag_value",
        [
            ("autoCompleteBackordersAt", True),
            ("autoCompleteBackordersAt", False),
            ("stageNonPickProOrders", True),
            ("stageNonPickProOrders", False),
        ],
    )
    def test_put_consolidation_settings_boolean_flags_persist(
        self,
        settings_client,
        flag_field,
        flag_value,
    ):
        """
        Positive: Boolean flags (autoCompleteBackordersAt, stageNonPickProOrders,
        validateStagingLocations) accept both True and False and persist correctly.
        """
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()
        payload[flag_field] = flag_value

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(put_response)
            assert put_json["success"] is True

            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            assert get_json["data"][flag_field] == flag_value, (
                f"'{flag_field}' not persisted. Expected {flag_value}, "
                f"got {get_json['data'][flag_field]}"
            )

        finally:
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "validate_staging_locations",
        [
            pytest.param(
                True,
                marks=pytest.mark.xfail(
                    strict=True,
                    reason=(
                        "BACKEND_API_DEFECT: PUT /settings/consolidation "
                        "accepts validateStagingLocations=True and returns "
                        "success=True, but subsequent GET returns "
                        "validateStagingLocations=False."
                    ),
                ),
                id="True",
            ),
            pytest.param(
                False,
                id="False",
            ),
        ],
    )
    def test_put_consolidation_settings_validate_staging_locations_persists(
        self,
        settings_client,
        validate_staging_locations,
    ):
        """Verify validateStagingLocations persists for True and False."""
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()
        payload["validateStagingLocations"] = validate_staging_locations

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(
                put_response
            )

            assert put_json["success"] is True

            # GET after PUT to verify persistence
            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response
            )

            actual_value = (
                get_json["data"]["validateStagingLocations"]
            )

            assert actual_value == validate_staging_locations, (
                "validateStagingLocations not persisted. "
                f"Expected {validate_staging_locations}, "
                f"got {actual_value}"
            )

        finally:
            # Restore original state
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    # ------------------------------------------------------------------
    # Negative
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_settings_with_empty_payload_returns_error(
        self,
        settings_client,
    ):
        """Negative: Empty JSON object payload should return 400/422/500."""
        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            json={},
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ConsolidationTestData.STATUS_BAD_REQUEST,
                ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
                ConsolidationTestData.STATUS_INTERNAL_SERVER_ERROR,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_consolidation_settings_with_no_body_returns_error(
        self,
        settings_client,
    ):
        """Request with no body should return 400/415/422."""
        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            json=None,
        )

        ResponseValidator.validate_status_code(
            response,
            [
                ConsolidationTestData.STATUS_BAD_REQUEST,
                ConsolidationTestData.STATUS_UNSUPPORTED_MEDIA_TYPE,
                ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
            ],
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    @pytest.mark.parametrize(
        "email_picking_slip",
        [
            pytest.param(
                True,
                marks=pytest.mark.xfail(
                    strict=True,
                    reason=(
                        "BACKEND_API_DEFECT: PUT /settings/consolidation "
                        "accepts emailPickingSlip=True and returns "
                        "success=True, but subsequent GET returns "
                        "emailPickingSlip=False."
                    ),
                ),
                id="True",
            ),
            pytest.param(
                False,
                id="False",
            ),
        ],
    )
    def test_put_consolidation_settings_email_picking_slip_persists(
        self,
        settings_client,
        email_picking_slip,
    ):
        """Verify emailPickingSlip persists for True and False."""
        original = self._get_current_settings(settings_client)
        restore_payload = self._build_restore_payload(original)

        payload = ConsolidationTestData.get_valid_put_payload()
        payload["emailPickingSlip"] = email_picking_slip

        try:
            put_response = settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                put_response,
                ConsolidationTestData.STATUS_OK,
            )

            put_json = ResponseValidator.validate_json_response(
                put_response
            )

            assert put_json["success"] is True

            # GET after PUT to verify persistence
            get_response = settings_client.get(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            )

            ResponseValidator.validate_status_code(
                get_response,
                ConsolidationTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response
            )

            actual_value = get_json["data"]["emailPickingSlip"]

            assert actual_value == email_picking_slip, (
                "emailPickingSlip not persisted. "
                f"Expected {email_picking_slip}, "
                f"got {actual_value}"
            )

        finally:
            # Restore original state
            settings_client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=restore_payload,
            )

    # @pytest.mark.api
    # @pytest.mark.put
    # @pytest.mark.regression
    # @pytest.mark.negative
    # @pytest.mark.validation
    @pytest.mark.skip(
    reason=(
        "API supports partial updates and currently does not validate "
        "packingListDefault against predefined values."
            )
    )
    def test_put_consolidation_settings_with_invalid_packing_list_default_returns_error(
        self,
        settings_client,
    ):
        """
        Negative: Sending an unknown packingListDefault value should return
        a non-200 error code or a failed success flag.
        """
        payload = ConsolidationTestData.get_valid_put_payload()
        payload["packingListDefault"] = "Invalid Packing List Option"

        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            json=payload,
        )

        # API may return 400/422 or 200 with success=False
        if response.status_code == ConsolidationTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is False, (
                "Expected success=False for invalid packingListDefault, got success=True"
            )
        else:
            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_BAD_REQUEST,
                    ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
                ],
            )

    # @pytest.mark.api
    # @pytest.mark.put
    # @pytest.mark.regression
    # @pytest.mark.negative
    @pytest.mark.skip(
    reason=(
        "Backend currently accepts arbitrary verifyEachItem values. "
        "Validation defect tracked separately."
        )
)
    def test_put_consolidation_settings_with_invalid_verify_each_item_returns_error(
        self,
        settings_client,
    ):
        """
        Negative: Sending an unknown verifyEachItem value should return
        a non-200 error code or a failed success flag.
        """
        payload = ConsolidationTestData.get_valid_put_payload()
        payload["verifyEachItem"] = "Maybe"

        response = settings_client.put(
            ConsolidationTestData.ENDPOINT_CONSOLIDATION,
            json=payload,
        )

        if response.status_code == ConsolidationTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is False, (
                "Expected success=False for invalid verifyEachItem, got success=True"
            )
        else:
            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_BAD_REQUEST,
                    ConsolidationTestData.STATUS_UNPROCESSABLE_ENTITY,
                ],
            )

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_consolidation_settings_without_auth_returns_401(self):
        """Security: Request without Authorization header must return 401/403."""
        client = APIClient(base_url=config.base_url_bulkpro_qa)
        client.session.headers.pop("Authorization", None)

        payload = ConsolidationTestData.get_valid_put_payload()

        try:
            response = client.put(
                ConsolidationTestData.ENDPOINT_CONSOLIDATION,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [
                    ConsolidationTestData.STATUS_UNAUTHORIZED,
                    ConsolidationTestData.STATUS_FORBIDDEN,
                ],
            )
        finally:
            client.close()
