"""
Test data and helper methods for Inventory Zone APIs.

API Covered:
GET /inventory-api/inventory/zones
"""


class InventoryZoneTestData:
    """Centralized test data for Inventory Zone APIs."""

    ENDPOINT_GET_INVENTORY_ZONES = (
        "/inventory/zones"
    )

    # ── Additional endpoints added for Batch 4 test files ────────────────────
    # GET /api/inventory/zones/locationnamezone (parameterless)
    ENDPOINT_ZONES_LOCATIONNAMEZONE: str = "/api/inventory/zones/locationnamezone"

    # GET /api/zones/carouselZones (legacy route)
    ENDPOINT_CAROUSEL_ZONES: str = "/api/zones/carouselZones"

    # GET /api/inventory/locations (BLOCKED — tenant-scoped, no QA data)
    ENDPOINT_INVENTORY_LOCATIONS: str = "/api/inventory/locations"

    # Standard envelope fields for non-legacy responses
    STANDARD_ENVELOPE_FIELDS: tuple = ("success", "data", "message", "errorCode")

    # Carousel zone item fields (observed from GET /api/zones/carouselZones)
    # PROBE_CONFIRMED 2026-08-18: actual fields are { zone, zoneName }
    # (not locationName as originally assumed)
    CAROUSEL_ZONE_ITEM_FIELDS: tuple = ("zone", "zoneName")

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    EXPECTED_TOP_LEVEL_FIELDS = {
        "success",
        "data",
    }

    EXPECTED_ZONE_FIELDS = {
        "id",
        "zone",
        "code",
        "name",
        "warehouseCode",
        "warehouseId",
        "parentZone",
        "parentZoneId",
        "storageZoneTypeId",
        "storageZoneTypeName",
        "carousel",
        "cartonFlow",
        "includeCfCarouselPick",
        "includeInTransactions",
        "includeInAutoBatch",
        "replenishmentZone",
        "stagingZone",
        "dynamicWarehouse",
        "allocable",
        "kanbanZone",
        "kanbanReplenishmentZone",
        "keepMasterLocation",
        "allowWholeClearLocation",
        "locationName",
        "label1",
        "label2",
        "label3",
        "label4",
        "caseLabel",
        "sequence",
        "isActive",
    }

    BOOLEAN_FIELDS = [
        "carousel",
        "cartonFlow",
        "includeCfCarouselPick",
        "includeInTransactions",
        "includeInAutoBatch",
        "replenishmentZone",
        "stagingZone",
        "dynamicWarehouse",
        "allocable",
        "kanbanZone",
        "kanbanReplenishmentZone",
        "keepMasterLocation",
        "allowWholeClearLocation",
        "isActive",
    ]

    REQUIRED_STRING_FIELDS = [
        "id",
        "zone",
        "code",
        "name",
        "locationName",
    ]

    @staticmethod
    def get_carton_flow_zones(inventory_response):
        """
        Return zones where cartonFlow=True.

        Each returned item contains the Inventory zone ID because this ID
        is used as cartonFlowId in the FlowRack PUT request.
        """

        return sorted(
            [
                {
                    "id": zone["id"],
                    "zone": zone["zone"],
                    "locationName": zone["locationName"],
                }
                for zone in inventory_response["data"]
                if zone.get("cartonFlow") is True
            ],
            key=lambda item: (
                item["zone"],
                item["locationName"],
            ),
        )

    @staticmethod
    def get_active_carton_flow_zones(inventory_response):
        """Return active Inventory zones where cartonFlow=True."""

        return sorted(
            [
                {
                    "id": zone["id"],
                    "zone": zone["zone"],
                    "locationName": zone["locationName"],
                }
                for zone in inventory_response["data"]
                if (
                    zone.get("cartonFlow") is True
                    and zone.get("isActive") is True
                )
            ],
            key=lambda item: (
                item["zone"],
                item["locationName"],
            ),
        )

    @staticmethod
    def get_first_active_carton_flow_zone(inventory_response):
        """
        Return the first active carton-flow zone.

        Raises AssertionError when no active carton-flow zone exists.
        """

        zones = (
            InventoryZoneTestData.get_active_carton_flow_zones(
                inventory_response,
            )
        )

        assert zones, (
            "No active Inventory zone with cartonFlow=True was found."
        )

        return zones[0]

    @staticmethod
    def get_different_active_carton_flow_zone(
        inventory_response,
        current_carton_flow_id=None,
    ):
        """
        Return an active carton-flow zone different from the current ID.

        When only one zone exists, the same zone may be returned.
        """

        zones = (
            InventoryZoneTestData.get_active_carton_flow_zones(
                inventory_response,
            )
        )

        assert zones, (
            "No active Inventory zone with cartonFlow=True was found."
        )

        for zone in zones:
            if zone["id"] != current_carton_flow_id:
                return zone

        return zones[0]

    @staticmethod
    def get_carton_flow_zone_ids(inventory_response):
        """Return all Inventory IDs where cartonFlow=True."""

        return {
            zone["id"]
            for zone in inventory_response["data"]
            if zone.get("cartonFlow") is True
        }

    @staticmethod
    def get_active_carton_flow_zone_ids(inventory_response):
        """Return active Inventory IDs where cartonFlow=True."""

        return {
            zone["id"]
            for zone in inventory_response["data"]
            if (
                zone.get("cartonFlow") is True
                and zone.get("isActive") is True
            )
        }

    @staticmethod
    def get_carton_flow_zone_mapping(inventory_response):
        """Return carton-flow zones as zone/locationName tuples."""

        return {
            (
                zone["zone"],
                zone["locationName"],
            )
            for zone in inventory_response["data"]
            if zone.get("cartonFlow") is True
        }

    @staticmethod
    def count_carton_flow_zones(inventory_response):
        """Return the number of Inventory carton-flow zones."""

        return len(
            InventoryZoneTestData.get_carton_flow_zones(
                inventory_response,
            )
        )