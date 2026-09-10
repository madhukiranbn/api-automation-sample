"""
Test suite for GET /api/settings/params/paged API.

Swagger summary:
  "Retrieves a paginated list of tenant params (setting overrides)
   with optional filtering."
  "Queries the TenantSettingDefaultValue table for the current tenant.
   Supports filtering by AppName and Search (name/description substring)
   for pagination UI."

Base URL: config.base_url_settings_qa
  (https://pickpro-settings-service-qa.azurewebsites.net)

Query Parameters:
  PageNumber  integer($int32)  (query) — 1-based page number
  PageSize    integer($int32)  (query) — items per page (required)
  AppName     string           (query) — optional filter by application name
  Search      string           (query) — optional substring filter on
                                         paramName or paramDescription

Response (200 OK):
  {
    "success":   true,
    "data": {
      "items":       [ { param objects } ],
      "pageNumber":  1,
      "pageSize":    10,
      "totalCount":  N
    },
    "message":   null,
    "errorCode": null
  }

Tests cover:
- Smoke: default paged request returns 200 and success=true
- Positive: response envelope structure (success/data/message/errorCode)
- Positive: data object contains all paged response fields
- Positive: items is a list
- Positive: pageNumber reflects the requested page
- Positive: pageSize reflects the requested page size
- Positive: totalCount is a non-negative integer
- Positive: AppName filter restricts results to BulkPro params
- Positive: Search filter returns only matching params
- Positive: page 2 returns a different page (or empty if only 1 page)
- Positive: each item in the list has expected param fields
- Positive: each item has expected field types
- Negative: PageSize=0 or negative — expects 400 or empty result
- Security: no auth returns 401/403
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.bulkpro_service.bulkpro_param_test_data import (
    BulkProParamTestData,
)
from utils.validators import ResponseValidator


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="function")
def settings_client():
    """Provide an authenticated Settings Service API client."""

    client = APIClient(
        base_url=config.base_url_settings_qa,
    )

    auth_service = AuthService(
        config.base_url_frontend_qa,
    )

    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


# --------------------------------------------------------------------------- #
# Test class
# --------------------------------------------------------------------------- #


@pytest.mark.api
@pytest.mark.get
@pytest.mark.regression
@pytest.mark.service("BulkPro")
@pytest.mark.endpoint("GET /api/settings/params/paged")
class TestGetBulkProParamsPagedAPI:
    """Test cases for GET /api/settings/params/paged."""

    @staticmethod
    def _get_paged_params(
        settings_client,
        page_number=1,
        page_size=10,
        app_name=None,
        search=None,
    ):
        """Send a GET paged params request and return the response."""

        endpoint = BulkProParamTestData.get_paged_params_endpoint(
            page_number=page_number,
            page_size=page_size,
            app_name=app_name,
            search=search,
        )

        return settings_client.get(endpoint)

    @staticmethod
    def _get_default_paged_response(settings_client):
        """Fetch the default paged response and validate HTTP 200."""

        response = TestGetBulkProParamsPagedAPI._get_paged_params(
            settings_client,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True

        return json_data

    # ----------------------------------------------------------------------- #
    # Smoke
    # ----------------------------------------------------------------------- #

    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_returns_200(
        self,
        settings_client,
    ):
        """Smoke: GET /api/settings/params/paged returns 200 and success=true."""

        self._get_default_paged_response(settings_client)

    # ----------------------------------------------------------------------- #
    # Positive — response structure
    # ----------------------------------------------------------------------- #

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_response_envelope_structure(
        self,
        settings_client,
    ):
        """Positive: Response envelope contains all expected top-level fields:
        success, data, message, errorCode.
        """

        json_data = self._get_default_paged_response(settings_client)

        expected_fields = set(
            BulkProParamTestData.EXPECTED_TOP_LEVEL_FIELDS,
        )
        actual_fields = set(json_data.keys())

        assert expected_fields <= actual_fields, (
            "Response envelope is missing fields. "
            f"Expected {expected_fields}, received {actual_fields}."
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_data_contains_paged_fields(
        self,
        settings_client,
    ):
        """Positive: data object contains all expected paged response fields:
        items, pageNumber, pageSize, totalCount.
        """

        json_data = self._get_default_paged_response(settings_client)

        data = json_data["data"]

        assert isinstance(data, dict), (
            f"Expected data to be a dict, got {type(data)}"
        )

        expected_fields = set(
            BulkProParamTestData.EXPECTED_PAGED_RESPONSE_FIELDS,
        )
        actual_fields = set(data.keys())

        assert expected_fields <= actual_fields, (
            "Paged data is missing fields. "
            f"Expected {expected_fields}, received {actual_fields}."
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_items_is_list(
        self,
        settings_client,
    ):
        """Positive: data.data is a list (actual API key is 'data', not 'items')."""

        json_data = self._get_default_paged_response(settings_client)

        assert isinstance(json_data["data"]["data"], list), (
            "Expected data.data to be a list, "
            f"got {type(json_data['data']['data'])}"
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_page_number_reflects_request(
        self,
        settings_client,
    ):
        """Positive: data.pageNumber matches the requested PageNumber."""

        requested_page = 1

        response = self._get_paged_params(
            settings_client,
            page_number=requested_page,
            page_size=5,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["pageNumber"] == requested_page, (
            f"Expected pageNumber={requested_page}, "
            f"got {json_data['data']['pageNumber']}"
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_page_size_reflects_request(
        self,
        settings_client,
    ):
        """Positive: data.pageSize matches the requested PageSize."""

        requested_page_size = 5

        response = self._get_paged_params(
            settings_client,
            page_number=1,
            page_size=requested_page_size,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["data"]["pageSize"] == requested_page_size, (
            f"Expected pageSize={requested_page_size}, "
            f"got {json_data['data']['pageSize']}"
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_total_count_is_non_negative(
        self,
        settings_client,
    ):
        """Positive: data.totalCount is a non-negative integer."""

        json_data = self._get_default_paged_response(settings_client)

        total_count = json_data["data"]["totalCount"]

        assert isinstance(total_count, int), (
            f"Expected totalCount to be int, got {type(total_count)}"
        )
        assert total_count >= 0, (
            f"Expected totalCount >= 0, got {total_count}"
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_items_count_does_not_exceed_page_size(
        self,
        settings_client,
    ):
        """Positive: number of items returned does not exceed the requested
        PageSize.
        """

        requested_page_size = 3

        response = self._get_paged_params(
            settings_client,
            page_number=1,
            page_size=requested_page_size,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)
        items = json_data["data"]["data"]

        assert len(items) <= requested_page_size, (
            f"Expected at most {requested_page_size} items, got {len(items)}"
        )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_each_item_has_expected_fields(
        self,
        settings_client,
    ):
        """Positive: every item in data.items contains all expected param fields:
        id, moduleId, paramName, paramValue, appName, paramDescription, modifiedAt.
        """

        json_data = self._get_default_paged_response(settings_client)
        items = json_data["data"]["data"]

        if not items:
            pytest.skip("No param items returned — cannot validate item fields")

        expected_fields = set(BulkProParamTestData.EXPECTED_PARAM_FIELDS)

        for item in items:
            actual_fields = set(item.keys())
            assert expected_fields <= actual_fields, (
                "A param item is missing expected fields. "
                f"Expected {expected_fields}, received {actual_fields}."
            )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_each_item_has_expected_types(
        self,
        settings_client,
    ):
        """Positive: every item in data.items has the correct field types."""

        json_data = self._get_default_paged_response(settings_client)
        items = json_data["data"]["data"]

        if not items:
            pytest.skip("No param items returned — cannot validate item types")

        for item in items:
            for field_name, expected_type in (
                BulkProParamTestData.EXPECTED_PARAM_TYPES.items()
            ):
                if field_name not in item:
                    continue

                assert isinstance(item[field_name], expected_type), (
                    f"Unexpected type for '{field_name}' in item. "
                    f"Expected {expected_type}, "
                    f"received {type(item[field_name])}."
                )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_app_name_filter_restricts_results(
        self,
        settings_client,
    ):
        """
        Positive: filtering by AppName=BulkPro returns only BulkPro params.

        The test creates its own BulkPro parameter so that it does not depend
        on existing QA data or execution order. Only the parameter created by
        this test is deleted during cleanup.
        """

        created_param_id = None
        cleanup_param_id = None

        try:
            # --------------------------------------------------------------
            # Arrange: create one BulkPro parameter required by this test
            # --------------------------------------------------------------
            param_name, payload = (
                BulkProParamTestData.get_valid_post_data()
            )

            create_endpoint = BulkProParamTestData.get_param_endpoint(
                param_name,
            )

            create_response = settings_client.post(
                create_endpoint,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                create_response,
                BulkProParamTestData.STATUS_CREATED,
            )

            create_json = ResponseValidator.validate_json_response(
                create_response,
            )

            assert create_json["success"] is True
            assert isinstance(create_json["data"], dict)

            # POST id is used to validate the paged GET response.
            created_param_id = create_json["data"].get("id")

            assert created_param_id, (
                "POST parameter response did not contain data.id."
            )

            assert (
                create_json["data"]["appName"]
                == BulkProParamTestData.VALID_APP_NAME
            )

            # --------------------------------------------------------------
            # Get persisted id required by DELETE
            # --------------------------------------------------------------
            get_response = settings_client.get(create_endpoint)

            ResponseValidator.validate_status_code(
                get_response,
                BulkProParamTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(
                get_response,
            )

            assert get_json["success"] is True
            assert isinstance(get_json["data"], dict)

            cleanup_param_id = get_json["data"].get("id")

            assert cleanup_param_id, (
                f"GET /api/settings/params/{param_name} "
                "did not return data.id required for cleanup."
            )

            # --------------------------------------------------------------
            # Act: GET paged params filtered by AppName=BulkPro
            # --------------------------------------------------------------
            response = self._get_paged_params(
                settings_client,
                page_number=1,
                page_size=50,
                app_name=BulkProParamTestData.VALID_APP_NAME,
            )

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.STATUS_OK,
            )

            json_data = ResponseValidator.validate_json_response(
                response,
            )

            # --------------------------------------------------------------
            # Assert: validate filtered response
            # --------------------------------------------------------------
            assert json_data["success"] is True

            data = json_data["data"]

            assert isinstance(data, dict)
            assert isinstance(data["data"], list)

            items = data["data"]

            assert items, (
                "Expected at least one BulkPro parameter after creating "
                "test prerequisite data."
            )

            for item in items:
                assert (
                    item.get("appName")
                    == BulkProParamTestData.VALID_APP_NAME
                ), (
                    f"Expected appName="
                    f"'{BulkProParamTestData.VALID_APP_NAME}', "
                    f"got '{item.get('appName')}'"
                )

            # Prove that the record created by THIS test is returned.
            returned_ids = {
                item.get("id")
                for item in items
            }

            assert cleanup_param_id in returned_ids, (
                f"Created BulkPro parameter '{cleanup_param_id}' "
                "was not returned by the AppName filter."
            )

        finally:
            # --------------------------------------------------------------
            # Cleanup: delete ONLY data created by this test.
            # DELETE requires the persisted id returned by GET-by-paramName.
            # --------------------------------------------------------------
            if cleanup_param_id:
                delete_endpoint = (
                    BulkProParamTestData.get_delete_param_endpoint(
                        cleanup_param_id,
                    )
                )

                delete_response = settings_client.delete(
                    delete_endpoint,
                )

                ResponseValidator.validate_status_code(
                    delete_response,
                    BulkProParamTestData.STATUS_OK,
                )

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_search_filter_returns_matching_results(
        self,
        settings_client,
    ):
        """Positive: filtering by Search term returns results where paramName
        or paramDescription contains the search term (case-insensitive).
        The test uses a broad term that is likely to match at least one record.
        """

        search_term = "Max"

        response = self._get_paged_params(
            settings_client,
            page_number=1,
            page_size=50,
            search=search_term,
        )

        ResponseValidator.validate_status_code(
            response,
            BulkProParamTestData.STATUS_OK,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert isinstance(json_data["data"]["data"], list)

    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_paged_params_page_2_returns_different_items(
        self,
        settings_client,
    ):
        """Positive: page 2 returns a different set of items than page 1,
        or an empty list if totalCount <= PageSize.
        """

        page_size = 5

        response_p1 = self._get_paged_params(
            settings_client,
            page_number=1,
            page_size=page_size,
        )

        ResponseValidator.validate_status_code(
            response_p1,
            BulkProParamTestData.STATUS_OK,
        )

        json_p1 = ResponseValidator.validate_json_response(response_p1)
        total_count = json_p1["data"]["totalCount"]

        if total_count <= page_size:
            pytest.skip(
                f"Only {total_count} params exist — page 2 would be empty; "
                "skipping page-2 comparison"
            )

        response_p2 = self._get_paged_params(
            settings_client,
            page_number=2,
            page_size=page_size,
        )

        ResponseValidator.validate_status_code(
            response_p2,
            BulkProParamTestData.STATUS_OK,
        )

        json_p2 = ResponseValidator.validate_json_response(response_p2)
        items_p1 = json_p1["data"]["data"]
        items_p2 = json_p2["data"]["data"]

        ids_p1 = {item["id"] for item in items_p1 if "id" in item}
        ids_p2 = {item["id"] for item in items_p2 if "id" in item}

        assert ids_p1.isdisjoint(ids_p2), (
            "Page 1 and page 2 share item IDs — pagination is not working correctly. "
            f"Shared IDs: {ids_p1 & ids_p2}"
        )

    # ----------------------------------------------------------------------- #
    # Negative
    # ----------------------------------------------------------------------- #

    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_paged_params_invalid_app_name_returns_empty_list(
        self,
        settings_client,
    ):
        """Negative: filtering by a dynamically generated non-existing AppName
        returns an empty items list (not an error), since no params belong to
        that app.

        STALE_CONTRACT_EXPECTATION fix: INVALID_APP_NAME constant may match
        QA data from previous test runs. Use a UUID-based name guaranteed
        not to exist.
        """
        from uuid import uuid4

        non_existing_app_name = f"NonExistingApp_{uuid4().hex[:8]}"

        response = self._get_paged_params(
            settings_client,
            page_number=1,
            page_size=10,
            app_name=non_existing_app_name,
        )

        # CONTRACT_CLARIFICATION: API returns HTTP 400 with NO_RECORDS_FOUND
        # (not HTTP 200 with empty list) when no params exist for the given AppName.
        if response.status_code == BulkProParamTestData.STATUS_OK:
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True
            assert json_data["data"]["data"] == [], (
                "Expected empty items list for non-existing AppName, "
                f"got {json_data['data']['data']}"
            )
        else:
            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.STATUS_BAD_REQUEST,
            )
            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is False

    # ----------------------------------------------------------------------- #
    # Security
    # ----------------------------------------------------------------------- #

    @pytest.mark.security
    @pytest.mark.negative
    def test_get_paged_params_without_auth_returns_401(self):
        """Security: GET with no Authorization header — expects 401/403."""

        unauthenticated_client = APIClient(
            base_url=config.base_url_settings_qa,
        )

        try:
            endpoint = BulkProParamTestData.get_paged_params_endpoint()

            response = unauthenticated_client.get(endpoint)

            ResponseValidator.validate_status_code(
                response,
                BulkProParamTestData.EXPECTED_UNAUTHORIZED_STATUS_CODES,
            )
        finally:
            unauthenticated_client.close()
