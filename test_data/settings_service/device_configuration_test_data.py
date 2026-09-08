"""
Test data for Device Configuration APIs.

POST   /api/settings/devices
GET    /api/settings/devices
GET    /api/settings/devices/information
PUT    /api/settings/devices/zone-update-all
DELETE /api/settings/devices/{id}

Reference IDs are fetched from the QA database when database access is
available.

When database access is unavailable, verified fallback values can be
provided through environment variables:

    DEVICE_MODEL_ID
    DEVICE_CONTROLLER_ID
    DEVICE_ZONE_ID

The database connection is read from the DB_CONNECTION_STRING
environment variable.
"""

import os
from datetime import datetime
from functools import lru_cache
from uuid import UUID, uuid4

from utils.db_client import DBClient
from utils.logger import get_logger

logger = get_logger(__name__)


class DeviceConfigurationTestData:
    """Test data for Device Configuration APIs."""

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    ENDPOINT_DEVICES = "/api/settings/devices"
    ENDPOINT_DEVICES_LIST = "/api/settings/devices"

    # Alias used by GET devices-list tests.
    ENDPOINT_GET_DEVICES_LIST = ENDPOINT_DEVICES_LIST

    ENDPOINT_DEVICE_INFORMATION = "/api/settings/devices/information"
    ENDPOINT_ZONE_UPDATE_ALL = "/api/settings/devices/zone-update-all"

    # ------------------------------------------------------------------ #
    # HTTP status codes
    # ------------------------------------------------------------------ #

    STATUS_OK = 200
    STATUS_CREATED = 201
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_CONFLICT = 409
    STATUS_UNSUPPORTED_MEDIA_TYPE = 415
    STATUS_UNPROCESSABLE_ENTITY = 422
    STATUS_INTERNAL_SERVER_ERROR = 500

    # ------------------------------------------------------------------ #
    # Common constants
    # ------------------------------------------------------------------ #

    NULL_GUID = "00000000-0000-0000-0000-000000000000"
    INVALID_GUID = "not-a-valid-guid"

    # Verified fallback values.
    #
    # Environment variables take priority over these constants.
    # Update these constants only when the values are confirmed in QA.
    FALLBACK_MODEL_ID = "14BF5111-1E04-4046-80E9-16D6F921B0DF"
    FALLBACK_CONTROLLER_ID = (
        "082B4965-EF16-4BC1-923F-16A4EF7EA664"
    )

    # No random fallback should be used for zoneId.
    # Provide a valid existing QA zone ID through DEVICE_ZONE_ID.
    FALLBACK_ZONE_ID = os.getenv("DEVICE_ZONE_ID", "").strip()

    # ------------------------------------------------------------------ #
    # Expected response fields
    # ------------------------------------------------------------------ #

    EXPECTED_TOP_LEVEL_FIELDS = [
        "success",
        "data",
        "message",
        "errorCode",
    ]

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
        "zoneList",
    ]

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

    # Alias used by test_deviceSettings_get_api.py.
    EXPECTED_LIST_DATA_FIELDS = EXPECTED_DEVICES_LIST_DATA_FIELDS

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

    # ------------------------------------------------------------------ #
    # SQL queries
    # ------------------------------------------------------------------ #

    QUERY_DEVICE_MODEL_ID = """
        SELECT TOP 1 CAST(Id AS NVARCHAR(36))
        FROM settings.DeviceModel
        WHERE Id IS NOT NULL
        ORDER BY Id
    """

    QUERY_DEVICE_CONTROLLER_ID = """
        SELECT TOP 1 CAST(Id AS NVARCHAR(36))
        FROM settings.DeviceController
        WHERE Id IS NOT NULL
        ORDER BY Id
    """

    # Confirm this table name against the QA database.
    QUERY_ZONE_ID = """
        SELECT TOP 1 CAST(ZoneId AS NVARCHAR(36))
        FROM settings.DeviceConfiguration
        WHERE ZoneId IS NOT NULL
        ORDER BY Id
    """

    # ------------------------------------------------------------------ #
    # GUID and reference-data helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def _validate_guid(
        value: object,
        field_name: str,
    ) -> str:
        """Validate a value as a non-null GUID."""
        if value is None:
            raise ValueError(
                f"No value was provided for {field_name}."
            )

        guid_value = str(value).strip()

        if not guid_value:
            raise ValueError(
                f"An empty value was provided for {field_name}."
            )

        try:
            UUID(guid_value)
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError(
                f"Invalid GUID configured for "
                f"{field_name}: {guid_value}"
            ) from exc

        return guid_value

    @staticmethod
    def _fetch_reference_id(
        query: str,
        field_name: str,
        fallback_value: str | None = None,
    ) -> str:
        """
        Fetch a reference ID from the QA database.

        If database access fails, a verified fallback value is used.
        """
        try:
            with DBClient() as db:
                value = db.fetch_scalar(query)

            reference_id = (
                DeviceConfigurationTestData._validate_guid(
                    value=value,
                    field_name=field_name,
                )
            )

            logger.info(
                f"Fetched {field_name} from QA database: "
                f"{reference_id}"
            )

            return reference_id

        except Exception as exc:
            logger.warning(
                f"Unable to fetch {field_name} from QA database. "
                f"Reason: {exc}"
            )

            if fallback_value:
                try:
                    validated_fallback = (
                        DeviceConfigurationTestData._validate_guid(
                            value=fallback_value,
                            field_name=f"fallback {field_name}",
                        )
                    )

                    logger.warning(
                        f"Using fallback {field_name}: "
                        f"{validated_fallback}"
                    )

                    return validated_fallback

                except ValueError as fallback_exc:
                    logger.error(
                        f"Configured fallback for {field_name} "
                        f"is invalid. Reason: {fallback_exc}"
                    )

            raise RuntimeError(
                f"Unable to obtain a valid {field_name}. "
                f"Database access failed and no valid fallback value "
                f"is configured. Set the corresponding environment "
                f"variable or enable access to the QA database."
            ) from exc

    @staticmethod
    @lru_cache(maxsize=1)
    def fetch_model_id() -> str:
        """Fetch and cache a valid device model ID."""
        environment_value = os.getenv(
            "DEVICE_MODEL_ID",
            "",
        ).strip()

        fallback_value = (
            environment_value
            or DeviceConfigurationTestData.FALLBACK_MODEL_ID
        )

        return DeviceConfigurationTestData._fetch_reference_id(
            query=DeviceConfigurationTestData.QUERY_DEVICE_MODEL_ID,
            field_name="modelId",
            fallback_value=fallback_value,
        )

    @staticmethod
    @lru_cache(maxsize=1)
    def fetch_controller_id() -> str:
        """Fetch and cache a valid device controller ID."""
        environment_value = os.getenv(
            "DEVICE_CONTROLLER_ID",
            "",
        ).strip()

        fallback_value = (
            environment_value
            or DeviceConfigurationTestData.FALLBACK_CONTROLLER_ID
        )

        return DeviceConfigurationTestData._fetch_reference_id(
            query=(
                DeviceConfigurationTestData
                .QUERY_DEVICE_CONTROLLER_ID
            ),
            field_name="controllerId",
            fallback_value=fallback_value,
        )

    @staticmethod
    @lru_cache(maxsize=1)
    def fetch_zone_id() -> str:
        """Fetch and cache a valid existing zone ID."""
        environment_value = os.getenv(
            "DEVICE_ZONE_ID",
            "",
        ).strip()

        fallback_value = (
            environment_value
            or DeviceConfigurationTestData.FALLBACK_ZONE_ID
        )

        return DeviceConfigurationTestData._fetch_reference_id(
            query=DeviceConfigurationTestData.QUERY_ZONE_ID,
            field_name="zoneId",
            fallback_value=fallback_value or None,
        )

    # ------------------------------------------------------------------ #
    # Unique-value generators
    # ------------------------------------------------------------------ #

    @staticmethod
    def generate_unique_device_number() -> str:
        """Generate a unique device number for every request."""
        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )
        unique_suffix = uuid4().hex[:8]

        return f"DEV_{timestamp}_{unique_suffix}"

    @staticmethod
    def generate_non_existing_guid() -> str:
        """Generate a valid GUID expected not to exist in QA."""
        return str(uuid4())

    # ------------------------------------------------------------------ #
    # POST /api/settings/devices payloads
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_create_device_payload() -> dict:
        """Return a valid device-creation payload."""
        return {
            "id": DeviceConfigurationTestData.NULL_GUID,
            "zoneId": (
                DeviceConfigurationTestData.fetch_zone_id()
            ),
            "deviceType": "abc",
            "deviceNumber": (
                DeviceConfigurationTestData
                .generate_unique_device_number()
            ),
            "modelId": (
                DeviceConfigurationTestData.fetch_model_id()
            ),
            "controllerId": (
                DeviceConfigurationTestData.fetch_controller_id()
            ),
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
        """Return a payload with modelId removed."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload.pop("modelId", None)

        return payload

    @staticmethod
    def get_payload_with_null_model_id() -> dict:
        """Return a payload with modelId set to null."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload["modelId"] = None

        return payload

    @staticmethod
    def get_payload_missing_controller_id() -> dict:
        """Return a payload with controllerId removed."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload.pop("controllerId", None)

        return payload

    @staticmethod
    def get_payload_with_null_controller_id() -> dict:
        """Return a payload with controllerId set to null."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload["controllerId"] = None

        return payload

    @staticmethod
    def get_payload_missing_device_number() -> dict:
        """Return a payload with deviceNumber removed."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload.pop("deviceNumber", None)

        return payload

    @staticmethod
    def get_payload_with_blank_device_number() -> dict:
        """Return a payload with an empty deviceNumber."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload["deviceNumber"] = ""

        return payload

    @staticmethod
    def get_payload_with_invalid_model_id_guid() -> dict:
        """Return a payload with a non-existing modelId."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload["modelId"] = (
            DeviceConfigurationTestData
            .generate_non_existing_guid()
        )

        return payload

    @staticmethod
    def get_payload_with_invalid_controller_id_guid() -> dict:
        """Return a payload with a non-existing controllerId."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )
        payload["controllerId"] = (
            DeviceConfigurationTestData
            .generate_non_existing_guid()
        )

        return payload

    @staticmethod
    def get_payload_with_malformed_guids() -> dict:
        """Return a payload with malformed GUID values."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_create_device_payload()
        )

        payload["modelId"] = (
            DeviceConfigurationTestData.INVALID_GUID
        )
        payload["controllerId"] = (
            DeviceConfigurationTestData.INVALID_GUID
        )
        payload["zoneId"] = (
            DeviceConfigurationTestData.INVALID_GUID
        )

        return payload

    # ------------------------------------------------------------------ #
    # GET /api/settings/devices/information
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_device_information_params(
        device_id: str,
    ) -> dict:
        """Return parameters for the device-information endpoint."""
        return {
            "id": device_id,
        }

    # ------------------------------------------------------------------ #
    # GET /api/settings/devices
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_devices_list_default_params() -> dict:
        """Return default device-list query parameters."""
        return {
            "StartRow": 1,
            "EndRow": 10,
            "SortColumn": 1,
            "SortOrder": 10,
            "ZoneId": "",
        }

    @staticmethod
    def get_devices_list_params_with_zone(
        zone_id: str,
    ) -> dict:
        """Return device-list parameters filtered by zone."""
        return {
            "StartRow": 1,
            "EndRow": 10,
            "SortColumn": 1,
            "SortOrder": 10,
            "ZoneId": zone_id,
        }

    # Backward-compatible aliases for GET tests.

    @staticmethod
    def get_list_default_params() -> dict:
        """Return default device-list query parameters."""
        return (
            DeviceConfigurationTestData
            .get_devices_list_default_params()
        )

    @staticmethod
    def get_list_params_with_zone(
        zone_id: str,
    ) -> dict:
        """Return device-list parameters filtered by zone."""
        return (
            DeviceConfigurationTestData
            .get_devices_list_params_with_zone(zone_id)
        )

    # ------------------------------------------------------------------ #
    # PUT /api/settings/devices/zone-update-all
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_valid_zone_update_payload(
        zone_id: str,
    ) -> dict:
        """Return a valid zone-specific update payload."""
        DeviceConfigurationTestData._validate_guid(
            value=zone_id,
            field_name="zoneId",
        )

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
        """Return an update payload without a zone filter."""
        return {
            "baudRate": 1,
            "parity": "abc",
            "wordLength": 1,
            "stopBit": 1,
            "hostPCComPort": "abc",
        }

    @staticmethod
    def get_zone_update_payload_missing_zone_id() -> dict:
        """Return an update payload without zoneId."""
        return (
            DeviceConfigurationTestData
            .get_valid_zone_update_payload_all_devices()
        )

    @staticmethod
    def get_zone_update_payload_with_null_zone_id() -> dict:
        """Return an update payload with zoneId set to null."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_zone_update_payload_all_devices()
        )
        payload["zoneId"] = None

        return payload

    @staticmethod
    def get_zone_update_payload_with_invalid_zone_id() -> dict:
        """Return an update payload with a non-existing zoneId."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_zone_update_payload_all_devices()
        )
        payload["zoneId"] = (
            DeviceConfigurationTestData
            .generate_non_existing_guid()
        )

        return payload

    @staticmethod
    def get_zone_update_payload_with_malformed_zone_id() -> dict:
        """Return an update payload with a malformed zoneId."""
        payload = (
            DeviceConfigurationTestData
            .get_valid_zone_update_payload_all_devices()
        )
        payload["zoneId"] = (
            DeviceConfigurationTestData.INVALID_GUID
        )

        return payload

    # ------------------------------------------------------------------ #
    # DELETE /api/settings/devices/{id}
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_delete_device_endpoint(
        device_id: str,
    ) -> str:
        """Return the DELETE endpoint for a device."""
        return (
            f"{DeviceConfigurationTestData.ENDPOINT_DEVICES}/"
            f"{device_id}"
        )