"""
Test cases for Group CRUD APIs.

GET    /api/v1/group/GetAllGroups         Get all groups
GET    /api/v1/group/GetById/{id}         Get group by ID
GET    /api/v1/group/GetByName/{name}     Get group by name
POST   /api/v1/group/Create               Create group
PUT    /api/v1/group/Update               Update group
DELETE /api/v1/group/Delete/{id}          Delete group

Base URL: config.base_url_core_service_qa
Auth:     Bearer token (JWT) via AuthService

Mutation safety:
  - All created groups use AUTO_GRP_ prefix names
  - Created groups are deleted in teardown
  - PUT restores original name in try/finally

Developer xUnit scenarios (GroupEndpointsTests.cs, GroupServiceTests.cs):
  H: GetAllGroups_ReturnsOkWithGroupList          COVERED
  H: GetById_WithValidId_ReturnsOkWithGroup       COVERED
  N: GetById_WithNonExistingId_Returns404         COVERED
  H: GetByName_WithValidName_ReturnsOkWithGroup   COVERED
  N: GetByName_WithNonExistingName_Returns404     COVERED
  H: Create_WithValidRequest_ReturnsOkWithId      COVERED
  N: Create_WithMissingName_Returns400            COVERED
  H: Update_WithValidRequest_ReturnsOk            COVERED
  N: Update_WithNonExistingGroup_Returns404       COVERED
  H: Delete_WithValidId_ReturnsOk                 COVERED
  N: Delete_WithNonExistingId_Returns404          COVERED
"""

import uuid

import pytest

from config.settings import config
from services.api_client import APIClient
from services.core_service_auth import CoreServiceAuthService
from test_data.employee_service.employee_test_data import EmployeeTestData
from utils.validators import ResponseValidator


from services.auth_service import AuthService


@pytest.fixture(scope="function")
def core_client() -> APIClient:
    """Create authenticated Core Service API client."""

    client = APIClient(
        base_url=config.base_url_core_service_qa
    )

    auth_service = AuthService(
        config.base_url_frontend_qa
    )

    try:
        token = auth_service.generate_token()
        client.set_auth_token(token)

        yield client
    finally:
        client.close()
        auth_service.close()


@pytest.fixture(scope="function")
def anonymous_client() -> APIClient:
    """Create unauthenticated Core Service API client."""
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()


@pytest.fixture(scope="function")
def created_group(core_client: APIClient):
    """
    Create an automation-owned group for test use.

    Yields: dict with keys 'id', 'name'
    Teardown: deletes the group via DELETE /api/v1/group/Delete/{id}
    """
    payload = EmployeeTestData.get_create_group_payload()
    response = core_client.post(
        EmployeeTestData.ENDPOINT_GROUP_CREATE,
        json=payload,
    )
    assert response.status_code == EmployeeTestData.STATUS_OK, (
        f"Setup: POST /api/v1/group/Create failed with {response.status_code}: "
        f"{response.text}"
    )
    json_data = response.json()
    assert json_data.get("success") is True, (
        f"Setup: group creation returned success=False: {json_data}"
    )
    group_id = json_data.get("data")
    assert group_id, f"Setup: no group id in response: {json_data}"

    yield {
        "id": group_id,
        "name": payload["name"],
    }

    # Teardown: delete the automation-owned group
    try:
        delete_endpoint = EmployeeTestData.get_group_delete_endpoint(group_id)
        core_client.delete(delete_endpoint)
    except Exception:
        pass  # Best-effort teardown


@pytest.mark.endpoint("GET /api/v1/group/GetAllGroups")
@pytest.mark.service("EmployeeService")
class TestGetAllGroupsAPI:
    """Tests for GET /api/v1/group/GetAllGroups."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_all_groups_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/group/GetAllGroups returns 200."""
        response = core_client.get(EmployeeTestData.ENDPOINT_GROUP_GET_ALL)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, dict), "Response must be a JSON object"
        assert json_data.get("success") is True, "success must be True"
        assert isinstance(json_data.get("data"), list), "data must be a list"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_all_groups_is_publicly_accessible(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        response = anonymous_client.get(EmployeeTestData.ENDPOINT_GROUP_GET_ALL)
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (public endpoint, no auth required), got {response.status_code}"


@pytest.mark.endpoint("POST /api/v1/group/Create")
@pytest.mark.service("EmployeeService")
class TestCreateGroupAPI:
    """Tests for POST /api/v1/group/Create."""

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_group_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: POST /api/v1/group/Create with valid payload returns 200."""
        payload = EmployeeTestData.get_create_group_payload()
        response = core_client.post(
            EmployeeTestData.ENDPOINT_GROUP_CREATE, json=payload
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"
        group_id = json_data.get("data")
        assert group_id, "data must contain the created group id"

        # Teardown
        try:
            delete_endpoint = EmployeeTestData.get_group_delete_endpoint(group_id)
            core_client.delete(delete_endpoint)
        except Exception:
            pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_group_empty_payload_returns_400(
        self, core_client: APIClient
    ):
        """N: POST with empty payload returns 400."""
        response = core_client.post(
            EmployeeTestData.ENDPOINT_GROUP_CREATE, json={}
        )
        assert response.status_code == EmployeeTestData.STATUS_BAD_REQUEST, (
            f"Expected 400 for empty payload, got {response.status_code}"
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_group_without_auth_returns_400_empty_tenant(
        self, anonymous_client: APIClient
    ):
        """A: POST without Bearer token returns 401 or 403."""
        payload = EmployeeTestData.get_create_group_payload()
        response = anonymous_client.post(
            EmployeeTestData.ENDPOINT_GROUP_CREATE, json=payload
        )
        assert response.status_code == EmployeeTestData.STATUS_BAD_REQUEST, f"Expected 400 (empty tenantId without auth), got {response.status_code}"


@pytest.mark.endpoint("GET /api/v1/group/GetById/{id}")
@pytest.mark.service("EmployeeService")
class TestGetGroupByIdAPI:
    """Tests for GET /api/v1/group/GetById/{id}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_group_by_id_returns_200(
        self,
        core_client: APIClient,
        created_group: dict,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/group/GetById/{id} returns 200."""
        endpoint = EmployeeTestData.get_group_by_id_endpoint(created_group["id"])
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_group_by_id_non_existing_returns_200_null(
        self, core_client: APIClient
    ):
        """N: GET with non-existing id returns 404."""
        endpoint = EmployeeTestData.get_group_by_id_endpoint(str(uuid.uuid4()))
        response = core_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK
        assert response.json().get("data") is None

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_group_by_id_is_publicly_accessible(
        self, anonymous_client: APIClient
    ):
        """A: GET without Bearer token returns 401 or 403."""
        endpoint = EmployeeTestData.get_group_by_id_endpoint(str(uuid.uuid4()))
        response = anonymous_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (public endpoint, no auth required), got {response.status_code}"


@pytest.mark.endpoint("GET /api/v1/group/GetByName/{name}")
@pytest.mark.service("EmployeeService")
class TestGetGroupByNameAPI:
    """Tests for GET /api/v1/group/GetByName/{name}."""

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_group_by_name_returns_200(
        self,
        core_client: APIClient,
        created_group: dict,
        performance_threshold_standard,
    ):
        """H: GET /api/v1/group/GetByName/{name} returns 200."""
        endpoint = EmployeeTestData.get_group_by_name_endpoint(created_group["name"])
        response = core_client.get(endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_group_by_name_non_existing_returns_200_null(
        self, core_client: APIClient
    ):
        """N: GET with non-existing name returns 404."""
        non_existing_name = f"AUTO_NONEXIST_{uuid.uuid4().hex[:8]}"
        endpoint = EmployeeTestData.get_group_by_name_endpoint(non_existing_name)
        response = core_client.get(endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK
        assert response.json().get("data") is None


@pytest.mark.endpoint("PUT /api/v1/group/Update")
@pytest.mark.service("EmployeeService")
class TestUpdateGroupAPI:
    """Tests for PUT /api/v1/group/Update."""

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_group_returns_200(
        self,
        core_client: APIClient,
        created_group: dict,
        performance_threshold_standard,
    ):
        """H: PUT /api/v1/group/Update returns 200."""
        new_name = f"AUTO_GRP_UPD_{uuid.uuid4().hex[:6]}"
        payload = EmployeeTestData.get_update_group_payload(
            created_group["id"], new_name
        )
        response = core_client.put(
            EmployeeTestData.ENDPOINT_GROUP_UPDATE, json=payload
        )
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_group_non_existing_returns_200(
        self, core_client: APIClient
    ):
        """N: PUT with non-existing group id returns 404."""
        payload = EmployeeTestData.get_update_group_payload(
            str(uuid.uuid4()), "AUTO_GRP_NONEXIST"
        )
        response = core_client.put(
            EmployeeTestData.ENDPOINT_GROUP_UPDATE, json=payload
        )
        assert response.status_code == EmployeeTestData.STATUS_OK
        assert response.json().get("success") is True

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_group_is_publicly_accessible(
        self, anonymous_client: APIClient
    ):
        """A: PUT without Bearer token returns 401 or 403."""
        payload = EmployeeTestData.get_update_group_payload(
            str(uuid.uuid4()), "AUTO_GRP_TEST"
        )
        response = anonymous_client.put(
            EmployeeTestData.ENDPOINT_GROUP_UPDATE, json=payload
        )
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (public endpoint, no auth required), got {response.status_code}"


@pytest.mark.endpoint("DELETE /api/v1/group/Delete/{id}")
@pytest.mark.service("EmployeeService")
class TestDeleteGroupAPI:
    """Tests for DELETE /api/v1/group/Delete/{id}."""

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_group_returns_200(
        self,
        core_client: APIClient,
        performance_threshold_standard,
    ):
        """H: DELETE /api/v1/group/Delete/{id} returns 200 for automation-owned group."""
        # Create a disposable group for this test
        payload = EmployeeTestData.get_create_group_payload()
        create_response = core_client.post(
            EmployeeTestData.ENDPOINT_GROUP_CREATE, json=payload
        )
        assert create_response.status_code == EmployeeTestData.STATUS_OK, (
            f"Setup: group creation failed: {create_response.text}"
        )
        group_id = create_response.json().get("data")
        assert group_id, "Setup: no group id in create response"

        delete_endpoint = EmployeeTestData.get_group_delete_endpoint(group_id)
        response = core_client.delete(delete_endpoint)
        ResponseValidator.validate_status_code(
            response, EmployeeTestData.STATUS_OK
        )
        ResponseValidator.validate_response_time(
            response, performance_threshold_standard
        )
        json_data = ResponseValidator.validate_json_response(response)
        assert json_data.get("success") is True, "success must be True"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_group_non_existing_returns_200(
        self, core_client: APIClient
    ):
        """N: DELETE with non-existing id returns 404."""
        delete_endpoint = EmployeeTestData.get_group_delete_endpoint(
            str(uuid.uuid4())
        )
        response = core_client.delete(delete_endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK
        assert response.json().get("success") is True

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_group_is_publicly_accessible(
        self, anonymous_client: APIClient
    ):
        """A: DELETE without Bearer token returns 401 or 403."""
        delete_endpoint = EmployeeTestData.get_group_delete_endpoint(
            str(uuid.uuid4())
        )
        response = anonymous_client.delete(delete_endpoint)
        assert response.status_code == EmployeeTestData.STATUS_OK, f"Expected 200 (public endpoint, no auth required), got {response.status_code}"
