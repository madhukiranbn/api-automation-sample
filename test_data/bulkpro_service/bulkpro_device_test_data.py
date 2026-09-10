"""
Test data for BulkPro Device and Login APIs.

POST /api/device/DeviceAPI  (RequestType: GETDSNAMESLIST)
POST /api/device/DeviceAPI  (RequestType: GETIDLIST)
POST /api/login/LoginAPI    (RequestType: LOGIN)
POST /api/device/DeviceAPI  (RequestType: GETAPPLIST)

These are legacy cookie/body-based APIs.
No Bearer token is required.
"""

import os


class BulkProDeviceTestData:
    """Test data for BulkPro Device and Login legacy APIs."""

    ENDPOINT_DEVICE_API = "/api/device/DeviceAPI"
    ENDPOINT_LOGIN_API = "/api/login/LoginAPI"

    STATUS_OK = 200
    STATUS_BAD_REQUEST = 400
    STATUS_UNAUTHORIZED = 401
    STATUS_FORBIDDEN = 403
    STATUS_NOT_FOUND = 404
    STATUS_INTERNAL_SERVER_ERROR = 500

    RESPONSE_WRAPPER_KEY = "Response"
    RESPONSE_STATUS_OK = "OK"

    REQUEST_TYPE_GET_DS_NAMES_LIST = "GETDSNAMESLIST"
    REQUEST_TYPE_GET_ID_LIST = "GETIDLIST"
    REQUEST_TYPE_LOGIN = "LOGIN"
    REQUEST_TYPE_GET_APP_LIST = "GETAPPLIST"

    QA_USERNAME = os.getenv("BULKPRO_USERNAME", "piyush_admin")
    QA_PASSWORD = os.getenv("BULKPRO_PASSWORD", "1234")
    QA_PC_NAME = os.getenv("BULKPRO_PC_NAME", "BP_Workstation")
    QA_DS_NAME = os.getenv("BULKPRO_DS_NAME", "SD")
    QA_LAST_NAME_FIRST_NAME = os.getenv(
        "BULKPRO_LAST_NAME_FIRST_NAME",
        "Piyush, Gupta",
    )

    @staticmethod
    def _base_request(request_type: str, ds_name: str = "", **kwargs) -> dict:
        body = {
            "Request": {
                "SessionID": "",
                "Status": "",
                "RequestType": request_type,
                "ResponseType": "",
                "LoggedInUserName": "",
                "PW": "",
                "PCName": "",
                "DSName": ds_name,
                "LastNameFirstName": "",
                "AppName": "",
                "isADLDS": False,
                "Data": "",
            }
        }

        body["Request"].update(kwargs)
        return body

    @staticmethod
    def get_get_ds_names_list_payload() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_GET_DS_NAMES_LIST,
        )

    @staticmethod
    def get_get_id_list_payload() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_GET_ID_LIST,
            ds_name=BulkProDeviceTestData.QA_DS_NAME,
        )

    @staticmethod
    def get_login_payload() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_LOGIN,
            ds_name=BulkProDeviceTestData.QA_DS_NAME,
            LoggedInUserName=BulkProDeviceTestData.QA_USERNAME,
            PW=BulkProDeviceTestData.QA_PASSWORD,
            PCName=BulkProDeviceTestData.QA_PC_NAME,
        )

    @staticmethod
    def get_login_payload_invalid_credentials() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_LOGIN,
            ds_name=BulkProDeviceTestData.QA_DS_NAME,
            LoggedInUserName="invalid_user_xyz",
            PW="wrong_password_xyz",
            PCName=BulkProDeviceTestData.QA_PC_NAME,
        )

    @staticmethod
    def get_login_payload_missing_username() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_LOGIN,
            ds_name=BulkProDeviceTestData.QA_DS_NAME,
            LoggedInUserName="",
            PW=BulkProDeviceTestData.QA_PASSWORD,
            PCName=BulkProDeviceTestData.QA_PC_NAME,
        )

    @staticmethod
    def get_login_payload_missing_password() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_LOGIN,
            ds_name=BulkProDeviceTestData.QA_DS_NAME,
            LoggedInUserName=BulkProDeviceTestData.QA_USERNAME,
            PW="",
            PCName=BulkProDeviceTestData.QA_PC_NAME,
        )

    @staticmethod
    def get_get_app_list_payload() -> dict:
        return BulkProDeviceTestData._base_request(
            BulkProDeviceTestData.REQUEST_TYPE_GET_APP_LIST,
            ds_name=BulkProDeviceTestData.QA_DS_NAME,
            LoggedInUserName=BulkProDeviceTestData.QA_USERNAME,
            PW=BulkProDeviceTestData.QA_PASSWORD,
            PCName=BulkProDeviceTestData.QA_PC_NAME,
            LastNameFirstName=BulkProDeviceTestData.QA_LAST_NAME_FIRST_NAME,
        )

    @staticmethod
    def get_invalid_request_type_payload() -> dict:
        return BulkProDeviceTestData._base_request("INVALID_REQUEST_TYPE")

    @staticmethod
    def get_missing_request_type_payload() -> dict:
        return BulkProDeviceTestData._base_request("")

    # Optional aliases for cleaner test usage
    get_ds_names_payload = get_get_ds_names_list_payload
    get_id_list_payload = get_get_id_list_payload
    get_app_list_payload = get_get_app_list_payload

    EXPECTED_RESPONSE_FIELDS = [
        "Status",
        "ResponseType",
        "ResponseSubType",
        "RequestType",
        "SessionTimeout",
        "isADLDS",
        "Data",
    ]

    EXPECTED_DS_NAME_FIELDS = [
        "ConnectionName",
        "ServerName",
        "DatabaseName",
    ]

    EXPECTED_DEVICE_FIELDS = [
        "PCName",
        "WSID",
        "DefaultAppName",
        "LabelPrinter",
        "Status",
    ]

    EXPECTED_LOGIN_DATA_FIELDS = [
        "LoggedInUserName",
        "LastNameFirstName",
        "PW",
        "PCName",
        "DSName",
        "AppName",
        "isADLDS",
        "IsAdmin",
        "Data",
    ]

    EXPECTED_APP_FIELDS = [
        "PCName",
        "User",
        "AppName",
        "AppURL",
        "AppDisplayName",
        "AppOrder",
        "AppVersion",
    ]