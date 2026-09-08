"""
Test data and helper methods for FlowRack Settings APIs.

APIs Covered:
GET /api/settings/workstations/carton-flow
GET /api/settings/workstations/carton-flow/zones
PUT /api/settings/workstations/carton-flow
"""


class FlowRackSettingsTestData:
    """Centralized test data for FlowRack Settings APIs."""

    ENDPOINT_GET_FLOWRACK_CARTON_FLOW = (
        "/api/settings/workstations/carton-flow"
    )

    ENDPOINT_GET_FLOWRACK_CARTON_FLOW_ZONES = (
        "/api/settings/workstations/carton-flow/zones"
    )

    ENDPOINT_PUT_FLOWRACK_CARTON_FLOW = (
        "/api/settings/workstations/carton-flow"
    )

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_TOP_LEVEL_FIELDS = {
        "success",
        "data",
        "message",
        "errorCode",
    }

    EXPECTED_CARTON_FLOW_DATA_FIELDS = {
        "cartonFlowId",
    }

    EXPECTED_CARTON_FLOW_ZONE_FIELDS = {
        "zone",
        "locationName",
    }

    EXPECTED_UPDATE_SUCCESS_MESSAGE = (
        "Carton flow workstation setting updated successfully."
    )

    @staticmethod
    def build_update_payload(carton_flow_id):
        """Build a valid FlowRack PUT request payload."""

        return {
            "cartonFlowId": carton_flow_id,
        }

    @staticmethod
    def build_null_payload():
        """Build a payload containing a null FlowRack ID."""

        return {
            "cartonFlowId": None,
        }

    @staticmethod
    def build_empty_string_payload():
        """Build a payload containing an empty FlowRack ID."""

        return {
            "cartonFlowId": "",
        }

    @staticmethod
    def build_invalid_type_payload():
        """Build a payload containing an invalid FlowRack ID type."""

        return {
            "cartonFlowId": 12345,
        }

    @staticmethod
    def build_missing_field_payload():
        """Build a payload without cartonFlowId."""

        return {}

    @staticmethod
    def get_carton_flow_id(response_json):
        """
        Return cartonFlowId from a FlowRack GET response.

        Supports:
        data = {"cartonFlowId": "..."}
        """

        data = response_json.get("data")

        if data is None:
            return None

        assert isinstance(data, dict), (
            "Expected FlowRack response data to be a dictionary or None."
        )

        return data.get("cartonFlowId")