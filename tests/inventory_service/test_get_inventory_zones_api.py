# """
# API tests for Inventory Zones.

# Endpoint:
# GET /inventory-api/inventory/zones
# """

# import pytest

# from config.settings import config
# from services.api_client import APIClient
# from services.auth_service import AuthService
# from utils.validators import ResponseValidator

# from test_data.inventory_service.inventory_zone_test_data import (
#     InventoryZoneTestData,
# )


# @pytest.fixture(scope="class")
# def inventory_zone_client():
#     """
#     Create authenticated Inventory Service API client.
#     """

#     auth_service = AuthService()

#     token = auth_service.get_access_token()

#     return APIClient(
#         base_url=config.base_url_inventory_qa,
#         token=token,
#     )


# @pytest.mark.endpoint(
#     "GET /inventory-api/inventory/zones"
# )
# @pytest.mark.service("Inventory")
# class TestGetInventoryZonesAPI:
#     """
#     Tests for retrieving inventory zones.
#     """

#     @staticmethod
#     def _get_inventory_response(
#         client,
#     ):
#         """
#         Execute Inventory Zones GET request.
#         """

#         response = client.get(
#             InventoryZoneTestData.ENDPOINT_GET_INVENTORY_ZONES,
#         )

#         ResponseValidator.validate_status_code(
#             response,
#             InventoryZoneTestData.STATUS_OK,
#         )

#         return ResponseValidator.validate_json_response(
#             response,
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.smoke
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_get_inventory_zones_returns_200(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Smoke:
#         Inventory Zones endpoint should return HTTP 200.
#         """

#         response = inventory_zone_client.get(
#             InventoryZoneTestData.ENDPOINT_GET_INVENTORY_ZONES,
#         )

#         ResponseValidator.validate_status_code(
#             response,
#             InventoryZoneTestData.STATUS_OK,
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_get_inventory_zones_success_is_true(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate success flag.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         assert json_data["success"] is True

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_get_inventory_zones_returns_list(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate data is a list.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         assert isinstance(
#             json_data["data"],
#             list,
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_zones_response_structure(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate top-level response fields.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         assert set(json_data.keys()) == (
#             InventoryZoneTestData
#             .EXPECTED_TOP_LEVEL_FIELDS
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_zone_contains_expected_fields(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate every inventory zone contains
#         all expected fields.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         for zone in json_data["data"]:

#             assert (
#                 set(zone.keys())
#                 == InventoryZoneTestData
#                 .EXPECTED_ZONE_FIELDS
#             )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_zone_required_string_fields(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate required string fields.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         for zone in json_data["data"]:

#             for field in (
#                 InventoryZoneTestData
#                 .REQUIRED_STRING_FIELDS
#             ):

#                 assert isinstance(
#                     zone[field],
#                     str,
#                 ), (
#                     f"{field} should be string."
#                 )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_zone_boolean_fields(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate all boolean fields.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         for zone in json_data["data"]:

#             for field in (
#                 InventoryZoneTestData
#                 .BOOLEAN_FIELDS
#             ):

#                 assert isinstance(
#                     zone[field],
#                     bool,
#                 ), (
#                     f"{field} should be bool."
#                 )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_zone_sequence_is_integer(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate sequence field.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         for zone in json_data["data"]:

#             assert isinstance(
#                 zone["sequence"],
#                 int,
#             )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.security
#     @pytest.mark.negative
#     def test_get_inventory_zones_without_auth_is_rejected(
#         self,
#     ):
#         """
#         Security:
#         Request without auth should fail.
#         """

#         client = APIClient(
#             base_url=config.base_url_inventory_qa,
#         )

#         response = client.get(
#             InventoryZoneTestData.ENDPOINT_GET_INVENTORY_ZONES,
#         )

#         ResponseValidator.validate_status_code(
#             response,
#             [
#                 InventoryZoneTestData.STATUS_UNAUTHORIZED,
#                 InventoryZoneTestData.STATUS_FORBIDDEN,
#             ],
#         )

#             @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_contains_carton_flow_zones(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate at least one carton flow zone exists.

#         This API is used as the source of truth for the
#         FlowRack Settings APIs.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         carton_flow_zones = (
#             InventoryZoneTestData.get_carton_flow_zones(
#                 json_data,
#             )
#         )

#         assert len(carton_flow_zones) > 0, (
#             "No carton flow zones were found in Inventory. "
#             "FlowRack Settings validation cannot continue."
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_carton_flow_zone_count(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate carton flow zone count.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         carton_flow_zone_count = (
#             InventoryZoneTestData.count_carton_flow_zones(
#                 json_data,
#             )
#         )

#         inventory_count = sum(
#             1
#             for zone in json_data["data"]
#             if zone["cartonFlow"]
#         )

#         assert (
#             carton_flow_zone_count
#             == inventory_count
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_carton_flow_zone_names_are_unique(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate carton flow zone names are unique.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         carton_flow_zones = (
#             InventoryZoneTestData.get_carton_flow_zones(
#                 json_data,
#             )
#         )

#         zone_names = [
#             zone["zone"]
#             for zone in carton_flow_zones
#         ]

#         assert len(zone_names) == len(
#             set(zone_names)
#         ), (
#             "Duplicate carton flow zone names found."
#         )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_carton_flow_location_names_not_empty(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate carton flow location names are populated.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         carton_flow_zones = (
#             InventoryZoneTestData.get_carton_flow_zones(
#                 json_data,
#             )
#         )

#         for zone in carton_flow_zones:

#             assert (
#                 zone["locationName"]
#             ), (
#                 "Location name should not be empty."
#             )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_active_carton_flow_zones(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate active carton flow zones.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         active_carton_flow_zones = (
#             InventoryZoneTestData
#             .get_active_carton_flow_zones(
#                 json_data,
#             )
#         )

#         for expected_zone in active_carton_flow_zones:

#             matching_zone = next(
#                 (
#                     zone
#                     for zone in json_data["data"]
#                     if (
#                         zone["zone"]
#                         == expected_zone["zone"]
#                     )
#                 ),
#                 None,
#             )

#             assert matching_zone is not None

#             assert (
#                 matching_zone["cartonFlow"]
#                 is True
#             )

#             assert (
#                 matching_zone["isActive"]
#                 is True
#             )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_get_inventory_carton_flow_zone_mapping(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate helper builds expected FlowRack payload.

#         This payload will be reused by the
#         FlowRack Settings API tests.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         expected_flowrack_response = (
#             InventoryZoneTestData
#             .get_carton_flow_zones(
#                 json_data,
#             )
#         )

#         assert isinstance(
#             expected_flowrack_response,
#             list,
#         )

#         for zone in expected_flowrack_response:

#             assert set(zone.keys()) == {
#                 "zone",
#                 "locationName",
#             }

#             assert isinstance(
#                 zone["zone"],
#                 str,
#             )

#             assert isinstance(
#                 zone["locationName"],
#                 str,
#             )

#     @pytest.mark.api
#     @pytest.mark.get
#     @pytest.mark.regression
#     @pytest.mark.validation
#     def test_inventory_carton_flow_zone_mapping_matches_inventory(
#         self,
#         inventory_zone_client,
#     ):
#         """
#         Validate helper output exactly matches Inventory
#         cartonFlow=True records.
#         """

#         json_data = self._get_inventory_response(
#             inventory_zone_client,
#         )

#         helper_result = (
#             InventoryZoneTestData
#             .get_carton_flow_zones(
#                 json_data,
#             )
#         )

#         expected = sorted(
#             [
#                 {
#                     "zone": zone["zone"],
#                     "locationName": zone["locationName"],
#                 }
#                 for zone in json_data["data"]
#                 if zone["cartonFlow"] is True
#             ],
#             key=lambda item: item["zone"],
#         )

#         assert helper_result == expected