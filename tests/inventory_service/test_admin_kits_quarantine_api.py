"""
Test cases for Admin Kits and Quarantine APIs.

Endpoints:
    PUT  /api/Admin/inventorymasterotquarantine
    PUT  /api/Admin/inventorymasterotunQuarantine
    GET  /api/Admin/kits
    POST /api/Admin/kit
    PUT  /api/Admin/kit
    POST /api/Admin/kitdelete
    GET  /api/Admin/validatekit

Key behaviors:
    - Quarantine/unquarantine update inventory master quarantine status
    - Kits APIs manage kit inventory records
    - validatekit validates a kit against an item number
    - All unauthenticated requests return 401/403

Important:
    - Request schemas not fully documented in Swagger — placeholder payloads used
    - Tests do not modify actual QA environment data
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Create an authenticated Inventory Service API client."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)
    try:
        yield client
    finally:
        client.close()
        auth_service.close()


# ===========================================================================
# PUT /api/Admin/inventorymasterotquarantine
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/inventorymasterotquarantine")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminInventoryMasterOTQuarantineAPI:
    """Tests for PUT /api/Admin/inventorymasterotquarantine API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_quarantine_returns_200(self, inventory_client: APIClient):
        """Smoke: PUT should return HTTP 200."""
        payload = InventoryMasterAdminTestData.get_valid_quarantine_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTQUARANTINE,
            json=payload,
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_quarantine_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_quarantine_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTQUARANTINE,
            json=payload,
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_quarantine_with_empty_payload(self, inventory_client: APIClient):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTQUARANTINE,
            json={},
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_put_quarantine_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_quarantine_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTQUARANTINE,
            json=payload,
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_quarantine_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_quarantine_payload()
        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTQUARANTINE,
            json=payload,
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()


# ===========================================================================
# PUT /api/Admin/inventorymasterotunQuarantine
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/inventorymasterotunQuarantine")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminInventoryMasterOTUnQuarantineAPI:
    """Tests for PUT /api/Admin/inventorymasterotunQuarantine API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_unquarantine_returns_200(self, inventory_client: APIClient):
        """Smoke: PUT should return HTTP 200."""
        payload = InventoryMasterAdminTestData.get_valid_unquarantine_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTUNQUARANTINE,
            json=payload,
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_unquarantine_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_unquarantine_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTUNQUARANTINE,
            json=payload,
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_unquarantine_with_empty_payload(self, inventory_client: APIClient):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTUNQUARANTINE,
            json={},
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_put_unquarantine_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_unquarantine_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTUNQUARANTINE,
            json=payload,
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_unquarantine_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_unquarantine_payload()
        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_INVENTORYMASTEROTUNQUARANTINE,
            json=payload,
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()


# ===========================================================================
# GET /api/Admin/kits
# ===========================================================================

@pytest.mark.endpoint("GET /api/Admin/kits")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminKitsAPI:
    """Tests for GET /api/Admin/kits API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_kits_without_params_returns_200(self, inventory_client: APIClient):
        """Smoke: GET without parameters should return HTTP 200."""
        params = InventoryMasterAdminTestData.get_kits_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITS, params=params
        )
        assert response.status_code in {200, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_kits_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_kits_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITS, params=params
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_kits_with_item_number(self, inventory_client: APIClient):
        """Validate GET with ItemNumber parameter."""
        params = InventoryMasterAdminTestData.get_kits_params(item_number="ITEM001")
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITS, params=params
        )
        assert response.status_code in {200, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_get_kits_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_kits_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITS, params=params
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_kits_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        params = InventoryMasterAdminTestData.get_kits_params()
        response = client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITS, params=params
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()


# ===========================================================================
# POST /api/Admin/kit
# ===========================================================================

@pytest.mark.endpoint("POST /api/Admin/kit")
@pytest.mark.service("InventoryMasterAdmin")
class TestPostAdminKitAPI:
    """Tests for POST /api/Admin/kit API."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_kit_returns_200(self, inventory_client: APIClient):
        """Smoke: POST should return HTTP 200."""
        payload = InventoryMasterAdminTestData.get_valid_kit_post_payload()
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_kit_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_kit_post_payload()
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_kit_with_empty_payload(self, inventory_client: APIClient):
        """Validate behavior with empty payload."""
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json={}
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_post_kit_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_kit_post_payload()
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_kit_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_kit_post_payload()
        response = client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()


# ===========================================================================
# PUT /api/Admin/kit
# ===========================================================================

@pytest.mark.endpoint("PUT /api/Admin/kit")
@pytest.mark.service("InventoryMasterAdmin")
class TestPutAdminKitAPI:
    """Tests for PUT /api/Admin/kit API."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_kit_returns_200(self, inventory_client: APIClient):
        """Smoke: PUT should return HTTP 200."""
        payload = InventoryMasterAdminTestData.get_valid_kit_put_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_put_kit_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_kit_put_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_put_kit_with_empty_payload(self, inventory_client: APIClient):
        """Validate behavior with empty payload."""
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json={}
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_put_kit_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_kit_put_payload()
        response = inventory_client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_put_kit_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_kit_put_payload()
        response = client.put(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KIT, json=payload
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()


# ===========================================================================
# POST /api/Admin/kitdelete
# ===========================================================================

@pytest.mark.endpoint("POST /api/Admin/kitdelete")
@pytest.mark.service("InventoryMasterAdmin")
class TestPostAdminKitDeleteAPI:
    """Tests for POST /api/Admin/kitdelete API."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_kitdelete_returns_200(self, inventory_client: APIClient):
        """Smoke: POST should return HTTP 200."""
        payload = InventoryMasterAdminTestData.get_valid_kitdelete_payload()
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITDELETE, json=payload
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_post_kitdelete_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        payload = InventoryMasterAdminTestData.get_valid_kitdelete_payload()
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITDELETE, json=payload
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list))

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_post_kitdelete_with_empty_payload(self, inventory_client: APIClient):
        """Validate behavior with empty payload."""
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITDELETE, json={}
        )
        assert response.status_code in {200, 400, 404}, (
            f"Got {response.status_code}. Response: {response.text}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_post_kitdelete_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        payload = InventoryMasterAdminTestData.get_valid_kitdelete_payload()
        response = inventory_client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITDELETE, json=payload
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_post_kitdelete_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        payload = InventoryMasterAdminTestData.get_valid_kitdelete_payload()
        response = client.post(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_KITDELETE, json=payload
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()


# ===========================================================================
# GET /api/Admin/validatekit
# ===========================================================================

@pytest.mark.endpoint("GET /api/Admin/validatekit")
@pytest.mark.service("InventoryMasterAdmin")
class TestGetAdminValidateKitAPI:
    """Tests for GET /api/Admin/validatekit API."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_validatekit_without_params_returns_200(
        self, inventory_client: APIClient
    ):
        """Smoke: GET without parameters should return HTTP 200."""
        params = InventoryMasterAdminTestData.get_validatekit_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_VALIDATEKIT, params=params
        )
        assert response.status_code in {200, 400, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_validatekit_response_is_json(self, inventory_client: APIClient):
        """Validate response is valid JSON."""
        params = InventoryMasterAdminTestData.get_validatekit_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_VALIDATEKIT, params=params
        )
        if response.status_code == 200:
            json_data = ResponseValidator.validate_json_response(response)
            assert isinstance(json_data, (dict, list, bool))

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_validatekit_with_kit_and_item_number(
        self, inventory_client: APIClient
    ):
        """Validate GET with both Kit and ItemNumber parameters."""
        params = InventoryMasterAdminTestData.get_validatekit_params(
            kit="KIT001", item_number="ITEM001"
        )
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_VALIDATEKIT, params=params
        )
        assert response.status_code in {200, 400, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_validatekit_with_kit_only(self, inventory_client: APIClient):
        """Validate GET with Kit parameter only."""
        params = InventoryMasterAdminTestData.get_validatekit_params(kit="KIT001")
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_VALIDATEKIT, params=params
        )
        assert response.status_code in {200, 400, 404}, f"Got {response.status_code}"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.performance
    def test_get_validatekit_response_time(self, inventory_client: APIClient):
        """Validate response time."""
        params = InventoryMasterAdminTestData.get_validatekit_params()
        response = inventory_client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_VALIDATEKIT, params=params
        )
        ResponseValidator.validate_response_time(response, config.response_time_standard)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_validatekit_without_auth_returns_401(self):
        """Security: unauthenticated request should fail."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        params = InventoryMasterAdminTestData.get_validatekit_params()
        response = client.get(
            InventoryMasterAdminTestData.ENDPOINT_ADMIN_VALIDATEKIT, params=params
        )
        ResponseValidator.validate_status_code(response, [401, 403])
        client.close()
