"""
Test data for BulkPro Param APIs.

Endpoints:
GET    /api/settings/params
GET    /api/settings/params/paged
GET    /api/settings/params/{paramName}
POST   /api/settings/params/{paramName}
PUT    /api/settings/params/{paramName}
PATCH  /api/settings/params/{paramName}/value
DELETE /api/settings/params/{id}
DELETE /api/settings/params?appName=
"""

from uuid import uuid4
from urllib.parse import quote

from test_data.common.api_status_codes import APIStatusCodes


class BulkProParamTestData(APIStatusCodes):
    """Test data and helper methods for BulkPro Param APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_PARAMS = "/api/settings/params"
    ENDPOINT_PARAMS_PAGED = "/api/settings/params/paged"

    @classmethod
    def get_param_endpoint(cls, param_name: str) -> str:
        """Return the endpoint for GET, POST, or PUT by param name."""

        encoded_param_name = quote(param_name, safe="")

        return f"{cls.ENDPOINT_PARAMS}/{encoded_param_name}"

    @classmethod
    def get_patch_param_value_endpoint(
        cls,
        param_name: str,
    ) -> str:
        """Return the PATCH endpoint for updating a parameter value."""

        encoded_param_name = quote(param_name, safe="")

        return (
            f"{cls.ENDPOINT_PARAMS}/"
            f"{encoded_param_name}/value"
        )

    @classmethod
    def get_delete_param_endpoint(cls, param_id: str) -> str:
        """Return the DELETE endpoint for a persisted parameter ID."""

        return f"{cls.ENDPOINT_PARAMS}/{param_id}"

    @classmethod
    def get_search_endpoint(cls, search_string: str) -> str:
        """Return the parameter search endpoint."""

        encoded_search_string = quote(search_string, safe="")

        return (
            f"{cls.ENDPOINT_PARAMS}"
            f"?searchString={encoded_search_string}"
        )

    @classmethod
    def get_delete_by_app_name_endpoint(
        cls,
        app_name: str,
    ) -> str:
        """Return the DELETE endpoint for an application name."""

        encoded_app_name = quote(app_name, safe="")

        return (
            f"{cls.ENDPOINT_PARAMS}"
            f"?appName={encoded_app_name}"
        )

    # ------------------------------------------------------------------ #
    # Application Data
    # ------------------------------------------------------------------ #

    VALID_APP_NAME = "BulkPro"
    INVALID_APP_NAME = "InvalidApplication"
    BULKPRO_MODULE_ID = 7

    # ------------------------------------------------------------------ #
    # Error Codes
    # ------------------------------------------------------------------ #

    ERROR_CODE_PARAM_NOT_FOUND = "PARAM_NOT_FOUND"
    ERROR_CODE_PARAM_ALREADY_EXISTS = "PARAM_ALREADY_EXISTS"
    ERROR_CODE_NO_RECORDS_FOUND = "NO_RECORDS_FOUND"

    # ------------------------------------------------------------------ #
    # Invalid Test Data
    # ------------------------------------------------------------------ #

    INVALID_UUID = "11111111-1111-1111-1111-111111111111"
    INVALID_ID_PLAINTEXT = "invalid-param-id"
    INVALID_ID_SPECIAL = "!@#$%^&*()"
    INVALID_ID_SQL = "' OR '1'='1"

    # ------------------------------------------------------------------ #
    # Expected Response Fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = (
        "success",
        "data",
        "message",
        "errorCode",
    )

    # CONTRACT_CLARIFICATION: GET by name returns id, moduleId, paramName,
    # paramDescription, paramValue, appName — but NOT modifiedAt.
    # POST response includes modifiedAt; GET by name does not.
    EXPECTED_PARAM_FIELDS = (
        "id",
        "moduleId",
        "paramName",
        "paramValue",
        "appName",
        "paramDescription",
    )

    EXPECTED_PARAM_TYPES = {
        "id": str,
        "moduleId": int,
        "paramName": str,
        "paramValue": str,
        "appName": str,
        "paramDescription": (str, type(None)),
    }

    # CONTRACT_CLARIFICATION: deployed API returns "data" key (not "items")
    # inside the paged data object: { data: [...], totalCount, pageNumber, pageSize }
    EXPECTED_PAGED_RESPONSE_FIELDS = (
        "data",
        "pageNumber",
        "pageSize",
        "totalCount",
    )

    # ------------------------------------------------------------------ #
    # Status code groups (convenience aliases)
    # ------------------------------------------------------------------ #

    EXPECTED_UNAUTHORIZED_STATUS_CODES = [
        APIStatusCodes.STATUS_UNAUTHORIZED,
        APIStatusCodes.STATUS_FORBIDDEN,
    ]

    EXPECTED_VALIDATION_ERROR_STATUS_CODES = [
        APIStatusCodes.STATUS_BAD_REQUEST,
        APIStatusCodes.STATUS_UNPROCESSABLE_ENTITY,
    ]

    # ------------------------------------------------------------------ #
    # Dynamic Test Data
    # ------------------------------------------------------------------ #

    @staticmethod
    def generate_unique_param_name() -> str:
        """Generate a unique parameter name for automation."""

        unique_value = uuid4().hex[:12]

        return f"AutoParam_{unique_value}"

    @staticmethod
    def generate_unique_param_value() -> str:
        """Generate a unique parameter value."""

        unique_value = uuid4().hex[:12]

        return f"AutoValue_{unique_value}"

    @staticmethod
    def generate_unique_description() -> str:
        """Generate a unique parameter description."""

        unique_value = uuid4().hex[:12]

        return f"Automation description {unique_value}"

    # ------------------------------------------------------------------ #
    # Payload Factory Methods
    # ------------------------------------------------------------------ #

    @classmethod
    def get_valid_post_data(cls) -> tuple:
        """Return a unique parameter name and valid POST payload."""

        param_name = cls.generate_unique_param_name()

        payload = {
            "paramValue": cls.generate_unique_param_value(),
            "paramDescription": cls.generate_unique_description(),
        }

        return param_name, payload

    @classmethod
    def get_valid_create_data(cls) -> tuple:
        """Return a unique parameter name and valid POST payload."""

        return cls.get_valid_post_data()

    @classmethod
    def get_create_payload(cls) -> dict:
        """Return a valid dynamic POST payload."""

        return {
            "paramValue": cls.generate_unique_param_value(),
            "paramDescription": cls.generate_unique_description(),
        }

    @classmethod
    def get_update_payload(cls) -> dict:
        """Return a valid dynamic PUT payload."""

        return {
            "paramValue": cls.generate_unique_param_value(),
        }

    @classmethod
    def get_patch_payload(cls) -> dict:
        """Return a valid dynamic PATCH payload."""

        return {
            "paramValue": cls.generate_unique_param_value(),
        }

    @classmethod
    def get_create_payload_missing_param_value(cls) -> dict:
        """Return a POST payload without paramValue."""

        return {
            "paramDescription": cls.generate_unique_description(),
        }

    @staticmethod
    def get_update_payload_missing_param_value() -> dict:
        """Return a PUT payload without paramValue."""

        return {}

    @staticmethod
    def get_patch_payload_missing_param_value() -> dict:
        """Return a PATCH payload without paramValue."""

        return {}

    @classmethod
    def get_create_payload_empty_param_value(cls) -> dict:
        """Return a POST payload containing an empty paramValue."""

        return {
            "paramValue": "",
            "paramDescription": cls.generate_unique_description(),
        }

    @staticmethod
    def get_create_payload_null_param_value() -> dict:
        """Return a POST payload containing a null paramValue."""

        return {
            "paramValue": None,
            "paramDescription": None,
        }

    @staticmethod
    def get_update_payload_empty_param_value() -> dict:
        """Return a PUT payload containing an empty paramValue."""

        return {
            "paramValue": "",
        }

    @staticmethod
    def get_patch_payload_empty_param_value() -> dict:
        """Return a PATCH payload containing an empty paramValue."""

        return {
            "paramValue": "",
        }

    @classmethod
    def get_paged_params_endpoint(
        cls,
        page_number: int = 1,
        page_size: int = 10,
        app_name: str = None,
        search: str = None,
    ) -> str:
        """Return the paged params endpoint with optional query parameters."""

        params = [
            f"PageNumber={page_number}",
            f"PageSize={page_size}",
        ]

        if app_name is not None:
            params.append(f"AppName={quote(app_name, safe='')}")

        if search is not None:
            params.append(f"Search={quote(search, safe='')}")

        return f"{cls.ENDPOINT_PARAMS_PAGED}?{'&'.join(params)}"

    @staticmethod
    def generate_non_existing_param_name() -> str:
        """Generate a param name guaranteed not to exist in the catalog."""

        unique_value = uuid4().hex[:12]

        return f"NonExistingParam_{unique_value}"

    @staticmethod
    def get_patch_payload_exceeding_max_length() -> dict:
        """Return a PATCH payload with paramValue exceeding 255 characters."""

        return {
            "paramValue": "X" * 256,
        }
