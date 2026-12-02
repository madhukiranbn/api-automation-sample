# """
# Test cases for GET /api/orders/OrderManager/menuindex API.

# Current Swagger KEY: order|GET|/api/orders/ordermanager/menuindex
# Backend: OrderManagerController.OrderManagerMenuIndex()
#   -> IOrderManagerService.GetMenuCountsAsync()
#   -> LegacyCommonResponse<OrderManagerMenuModel>

# Response envelope: LegacyCommonResponse<T>
#   { data, responseMessage:"Data Available", isExecuted:true, statusCode, messages }
# data: OrderManagerMenuModel
#   { openPicks:int, compPick:int, openPuts:int, compPuts:int,
#     openCounts:int, compCounts:int, compAdjust:int, compLocChange:int, reprocCount:int }

# Business intent: Returns menu-level order manager counts (open/completed picks, puts, counts,
#   adjustments, location changes, reprocess counts) scoped to the authenticated tenant.

# Developer scenario reconciliation (OrderManagerControllerTests.cs):
#   - OrderManagerMenuIndex_WhenServiceReturnsSuccess_ReturnsOkResult -> H (controller returns Ok).
#     COVERED by test_get_order_manager_menu_index_returns_200.

# Coverage: H (happy path + envelope), S (schema/contract), A (auth).
# Read-only — no mutation, no cleanup required.
# """

# import pytest

# from config.settings import config
# from services.api_client import APIClient
# from services.auth_service import AuthService
# from test_data.order_service.location_assignment_test_data import LocationAssignmentTestData
# from utils.validators import ResponseValidator


# @pytest.fixture(scope="function")
# def order_service_client() -> APIClient:
#     """Create Order Service API client with a dynamic bearer token."""
#     client = APIClient(base_url=config.base_url)

#     auth_service = AuthService(config.base_url_frontend_qa)
#     token = auth_service.generate_token()
#     client.set_auth_token(token)

#     yield client

#     client.close()
#     auth_service.close()


# class TestGetOrderManagerMenuIndexAPI:
#     """Tests for GET /api/orders/OrderManager/menuindex."""

#     ENDPOINT = LocationAssignmentTestData.ENDPOINT_ORDER_MANAGER_MENU_INDEX

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.smoke
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_get_order_manager_menu_index_returns_200(
#         self,
#         order_service_client,
#         performance_threshold_standard,
#     ):
#         """H: happy path returns 200 with a valid LegacyCommonResponse envelope.
#         Developer scenario: OrderManagerMenuIndex_WhenServiceReturnsSuccess_ReturnsOkResult.
#         """
#         response = order_service_client.get(self.ENDPOINT)

#         ResponseValidator.validate_status_code(
#             response,
#             LocationAssignmentTestData.STATUS_OK,
#         )
#         ResponseValidator.validate_response_time(
#             response,
#             performance_threshold_standard,
#         )

#         json_data = ResponseValidator.validate_json_response(response)

#         assert json_data["isExecuted"] is True
#         assert json_data["responseMessage"] == LocationAssignmentTestData.EXPECTED_RESPONSE_MESSAGE
#         # data is an object (OrderManagerMenuModel) — always present (counts default to 0).
#         assert isinstance(json_data["data"], dict)

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_get_order_manager_menu_index_response_structure(
#         self,
#         order_service_client,
#     ):
#         """S: LegacyCommonResponse envelope + OrderManagerMenuModel fields match contract."""
#         response = order_service_client.get(self.ENDPOINT)

#         ResponseValidator.validate_status_code(
#             response,
#             LocationAssignmentTestData.STATUS_OK,
#         )

#         json_data = ResponseValidator.validate_json_response(response)

#         for field in LocationAssignmentTestData.EXPECTED_LEGACY_ENVELOPE_FIELDS:
#             assert field in json_data

#         data = json_data["data"]
#         for field in LocationAssignmentTestData.EXPECTED_MENU_MODEL_FIELDS:
#             assert field in data

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_get_order_manager_menu_index_counts_are_non_negative_integers(
#         self,
#         order_service_client,
#     ):
#         """S: all count fields are non-negative integers (counts can never be negative)."""
#         response = order_service_client.get(self.ENDPOINT)

#         ResponseValidator.validate_status_code(
#             response,
#             LocationAssignmentTestData.STATUS_OK,
#         )

#         json_data = ResponseValidator.validate_json_response(response)
#         data = json_data["data"]

#         for field in LocationAssignmentTestData.EXPECTED_MENU_MODEL_FIELDS:
#             assert isinstance(data[field], int), (
#                 f"Field '{field}' expected int, got {type(data[field])}"
#             )
#             assert data[field] >= 0, (
#                 f"Field '{field}' expected >= 0, got {data[field]}"
#             )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.security
#     @pytest.mark.negative
#     def test_get_order_manager_menu_index_without_auth_returns_401(self):
#         """A: no bearer token -> 401/403."""
#         client = APIClient(base_url=config.base_url)
#         client.session.headers.pop("Authorization", None)

#         try:
#             response = client.get(self.ENDPOINT)

#             ResponseValidator.validate_status_code(
#                 response,
#                 [
#                     LocationAssignmentTestData.STATUS_UNAUTHORIZED
#                 ],
#             )
#         finally:
#             client.close()