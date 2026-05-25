class WorkstationPreferencesTestData:

    ENDPOINT_WORKSTATION_SETUP = "/api/settings/workstations/setup"
    ENDPOINT_WORKSTATIONS = "/api/settings/workstations"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    VALID_WORKSTATION_PAYLOAD = {
        "printReportLocation": "Packing_Desk_4_Laser",
        "printLabelLocation": "ZEBRA-SHIP-01",
        "scanVerifyPicks": True,
        "scanVerifyPutAways": True,
        "scanVerifyCounts": True,
        "locationControl": True,
        "podNumberConnectedTo": 0,
        "storageContainerControl": True,
        "cartonFlowZoneConnectedTo": "ZONE_B",
        "addInventoryMapLocation": True,
    }