"""
Test data for Device Configuration API.
POST /api/settings/devices

modelId and controllerId are fetched at runtime from the QA database:
  - settings.DeviceModel      → modelId
  - settings.DeviceController → controllerId

DB connection is read from DB_CONNECTION_STRING environment variable.
"""

from datetime import datetime
from uuid import uuid4

from utils.db_client import DBClient
from utils.logger import get_logger

logger = get_logger(__name__)


class DeviceConfigurationTestData:
    """Device Configuration API test data."""

    ENDPOINT_DEVICES = "/api/settings/devices"

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_INTERNAL_SERVER_ERROR = 500

    # Null GUID used for new record creation (as required by the API)
    NULL_GUID = "00000000-0000-0000-0000-000000000000"

    # Fallback constants — used only when DB is unreachable
    # These are sourced from settings.DeviceModel and settings.DeviceController (QA DB)
    FALLBACK_MODEL_ID = "14BF5111-1E04-4046-80E9-16D6F921B0DF"
    FALLBACK_CONTROLLER_ID = "082B4965-EF16-4BC1-923F-16A4EF7EA664"

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    # SQL queries to fetch reference data from QA DB
    QUERY_DEVICE_MODEL_ID = (
        "SELECT TOP 1 CAST(Id AS NVARCHAR(36)) FROM settings.DeviceModel"
    )
    QUERY_DEVICE_CONTROLLER_ID = (
        "SELECT TOP 1 CAST(Id AS NVARCHAR(36)) FROM settings.DeviceController"
    )

    @staticmethod
    def fetch_model_id() -> str:
        """
        Fetch a valid modelId from settings.DeviceModel in the QA database.
        Falls back to FALLBACK_MODEL_ID if the DB is unreachable.
        """
        try:
            with DBClient() as db:
                value = db.fetch_scalar(
                    DeviceConfigurationTestData.QUERY_DEVICE_MODEL_ID
                )

            if not value:
                raise ValueError("No rows returned from settings.DeviceModel.")

            model_id = str(value).strip()
            logger.info(f"Fetched modelId from DB: {model_id}")
            return model_id

        except Exception as exc:
            logger.warning(
                f"DB fetch for modelId failed — using fallback. Reason: {exc}"
            )
            return DeviceConfigurationTestData.FALLBACK_MODEL_ID

    @staticmethod
    def fetch_controller_id() -> str:
        """
        Fetch a valid controllerId from settings.DeviceController in the QA database.
        Falls back to FALLBACK_CONTROLLER_ID if the DB is unreachable.
        """
        try:
            with DBClient() as db:
                value = db.fetch_scalar(
                    DeviceConfigurationTestData.QUERY_DEVICE_CONTROLLER_ID
                )

            if not value:
                raise ValueError("No rows returned from settings.DeviceController.")

            controller_id = str(value).strip()
            logger.info(f"Fetched controllerId from DB: {controller_id}")
            return controller_id

        except Exception as exc:
            logger.warning(
                f"DB fetch for controllerId failed — using fallback. Reason: {exc}"
            )
            return DeviceConfigurationTestData.FALLBACK_CONTROLLER_ID

    @staticmethod
    def generate_unique_device_number() -> str:
        """
        Generate a unique device number using timestamp + uuid4 microseconds.
        TenantId + ZoneId + DeviceNumber must be unique per DB constraint.
        """
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S_%f")
        unique_id = str(uuid4())[:8]
        return f"DEV_{timestamp}_{unique_id}"

    @staticmethod
    def generate_random_zone_id() -> str:
        """Generate a random zone GUID for each test execution."""
        return str(uuid4())

    @staticmethod
    def get_valid_create_device_payload() -> dict:
        """
        Return a valid payload for creating a new device configuration.

        - id:           NULL_GUID (required by API for new record creation)
        - modelId:      fetched at runtime from settings.DeviceModel (QA DB)
        - controllerId: fetched at runtime from settings.DeviceController (QA DB)
        - deviceNumber: unique per call to satisfy TenantId+ZoneId+DeviceNumber constraint
        - zoneId:       random GUID per call
        """
        return {
            "id": DeviceConfigurationTestData.NULL_GUID,
            "zoneId": DeviceConfigurationTestData.generate_random_zone_id(),
            "deviceType": "abc",
            "deviceNumber": DeviceConfigurationTestData.generate_unique_device_number(),
            "modelId": DeviceConfigurationTestData.fetch_model_id(),
            "controllerId": DeviceConfigurationTestData.fetch_controller_id(),
            "controllerTermPort": "abc",
            "arrowDirection": "abc",
            "lightDirection": "abc",
            "useLaserPointer": True,
            "lightTreeNumber": 0,
            "beginAddress": 0,
            "displayPositions": 0,
            "displayCharacters": 0,
            "pairKey": "automation-pair-key",
            "hostPCComPort": "abc",
            "baudRate": 0,
            "parity": "abc",
            "wordLength": 0,
            "stopBit": 0,
        }

    @staticmethod
    def get_payload_missing_model_id() -> dict:
        """Return payload with modelId removed."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload.pop("modelId", None)
        return payload

    @staticmethod
    def get_payload_with_null_model_id() -> dict:
        """Return payload with modelId set to null."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload["modelId"] = None
        return payload

    @staticmethod
    def get_payload_missing_controller_id() -> dict:
        """Return payload with controllerId removed."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload.pop("controllerId", None)
        return payload

    @staticmethod
    def get_payload_with_null_controller_id() -> dict:
        """Return payload with controllerId set to null."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload["controllerId"] = None
        return payload

    @staticmethod
    def get_payload_missing_device_number() -> dict:
        """Return payload with deviceNumber removed."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload.pop("deviceNumber", None)
        return payload

    @staticmethod
    def get_payload_with_blank_device_number() -> dict:
        """Return payload with deviceNumber set to empty string."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload["deviceNumber"] = ""
        return payload

    @staticmethod
    def get_payload_with_invalid_model_id_guid() -> dict:
        """Return payload with a valid GUID format but non-existent modelId."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload["modelId"] = str(uuid4())
        return payload

    @staticmethod
    def get_payload_with_invalid_controller_id_guid() -> dict:
        """Return payload with a valid GUID format but non-existent controllerId."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload["controllerId"] = str(uuid4())
        return payload

    @staticmethod
    def get_payload_with_malformed_guids() -> dict:
        """Return payload with malformed (non-GUID) strings for GUID fields."""
        payload = DeviceConfigurationTestData.get_valid_create_device_payload()
        payload["modelId"] = "not-a-valid-guid"
        payload["controllerId"] = "not-a-valid-guid"
        payload["zoneId"] = "not-a-valid-guid"
        return payload

    # ------------------------------------------------------------------ #
    # GET Device Information
    # GET /api/settings/devices/information?id={deviceId}
    # ------------------------------------------------------------------ #

    ENDPOINT_DEVICE_INFORMATION = "/api/settings/devices/information"

    EXPECTED_DEVICE_INFO_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_DEVICE_INFO_DATA_FIELDS = [
        "id",
        "deviceId",
        "zoneId",
        "deviceType",
        "deviceNumber",
        "modelId",
        "modelName",
        "controllerId",
        "controllerName",
        "controllerTermPort",
        "arrowDirection",
        "lightDirection",
        "useLaserPointer",
        "lightTreeNumber",
        "beginAddress",
        "displayPositions",
        "displayCharacters",
        "pairKey",
        "hostPCComPort",
        "baudRate",
        "parity",
        "wordLength",
        "stopBit",
        "isActive",
        "createdDate",
        "createdBy",
        "modifiedDate",
        "modifiedBy",
        "deviceModels",
        "deviceControllers",
    ]

    @staticmethod
    def get_device_information_params(device_id: str) -> dict:
        """Return query params for GET /api/settings/devices/information."""
        return {"id": device_id}

    # ------------------------------------------------------------------ #
    # GET Devices List
    # GET /api/settings/devices?StartRow=&EndRow=&SortColumn=&SortOrder=&ZoneId=
    # ------------------------------------------------------------------ #

    ENDPOINT_DEVICES_LIST = "/api/settings/devices"

    EXPECTED_DEVICES_LIST_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

    EXPECTED_DEVICES_LIST_DATA_FIELDS = [
        "recordsTotal",
        "recordsFiltered",
        "devicePreferences",
    ]

    EXPECTED_DEVICE_PREFERENCE_FIELDS = [
        "id",
        "deviceId",
        "zoneId",
        "deviceType",
        "deviceNumber",
        "modelId",
        "modelName",
        "controllerId",
        "controllerName",
        "controllerTermPort",
        "arrowDirection",
        "lightDirection",
        "useLaserPointer",
        "lightTreeNumber",
        "beginAddress",
        "displayPositions",
        "displayCharacters",
        "isActive",
    ]

    @staticmethod
    def get_devices_list_default_params() -> dict:
        """Return default query params for GET /api/settings/devices."""
        return {
            "StartRow": 1,
            "EndRow": 10,
            "SortColumn": 1,
            "SortOrder": 10,
            "ZoneId": "",
        }

    @staticmethod
    def get_devices_list_params_with_zone(zone_id: str) -> dict:
        """Return query params for GET /api/settings/devices filtered by ZoneId."""
        return {
            "StartRow": 1,
            "EndRow": 10,
            "SortColumn": 1,
            "SortOrder": 10,
            "ZoneId": zone_id,
        }

    # ------------------------------------------------------------------ #
    # PUT Zone Update All Devices
    # PUT /api/settings/devices/zone-update-all
    # ------------------------------------------------------------------ #

    ENDPOINT_ZONE_UPDATE_ALL = "/api/settings/devices/zone-update-all"

    @staticmethod
    def get_valid_zone_update_payload(zone_id: str) -> dict:
        """
        Return a valid payload for PUT /api/settings/devices/zone-update-all
        scoped to a specific zone.
        zoneId must be a valid zone that contains at least one device.
        """
        return {
            "zoneId": zone_id,
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    @staticmethod
    def get_valid_zone_update_payload_all_devices() -> dict:
        """
        Return a valid payload for PUT /api/settings/devices/zone-update-all
        that updates ALL device configuration records (no zone filter).
        Per API spec: bulk-updates communication settings for all device
        configuration records when zoneId is omitted or empty.
        """
        return {
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    @staticmethod
    def get_zone_update_payload_missing_zone_id() -> dict:
        """Return payload with zoneId removed."""
        return {
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    @staticmethod
    def get_zone_update_payload_with_null_zone_id() -> dict:
        """Return payload with zoneId set to null."""
        return {
            "zoneId": None,
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    @staticmethod
    def get_zone_update_payload_with_invalid_zone_id() -> dict:
        """Return payload with a valid GUID format but non-existent zoneId."""
        return {
            "zoneId": str(uuid4()),
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    @staticmethod
    def get_zone_update_payload_with_malformed_zone_id() -> dict:
        """Return payload with a malformed (non-GUID) zoneId."""
        return {
            "zoneId": "not-a-valid-guid",
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    # ------------------------------------------------------------------ #
    # DELETE Device Configuration
    # DELETE /api/settings/devices/{id}
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_delete_device_endpoint(device_id: str) -> str:
        """Return the DELETE endpoint for a specific device configuration."""
        return f"/api/settings/devices/{device_id}"
