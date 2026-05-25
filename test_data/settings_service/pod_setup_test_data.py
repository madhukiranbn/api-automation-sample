"""
Test data for Pod Setup APIs.
"""

from test_data.common.api_status_codes import APIStatusCodes


class PodSetupTestData(APIStatusCodes):
    """Pod Setup API test data."""

    ENDPOINT_POD_SETUP = "/api/settings/system/pod-setup"

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_POD_SETUP_FIELDS = [
        "orderSort",
        "cartonFlowDisplay",
        "autoDisplayImage",
        "osFieldNameRed",
        "osTextRed",
        "osFieldNameGreen",
        "osTextGreen",
        "osFieldNameBlue",
        "osTextBlue",
    ]

    VALID_PUT_POD_SETUP_PAYLOAD = {
        "orderSort": "ORDER_NUMBER_ASC",
        "cartonFlowDisplay": "ZONE_VIEW",
        "autoDisplayImage": True,
        "redField": "priority",
        "redCriteria": "HIGH",
        "greenField": "status",
        "greenCriteria": "COMPLETED",
        "blueField": "type",
        "blueCriteria": "PICK",
    }

    VALID_PATCH_POD_SETUP_PAYLOAD = {
        "orderSort": "ORDER_NUMBER_001",
        "cartonFlowDisplay": "ZONE_VIEW_1",
        "autoDisplayImage": False,
        "redField": "priority1",
        "redCriteria": "LOW",
        "greenField": "status_1",
        "greenCriteria": "COMPLETED_1",
        "blueField": "type_1",
        "blueCriteria": "PICK_1",
    }