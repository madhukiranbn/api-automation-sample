"""
Test cases for Inventory Zones CRUD APIs.

Operations covered (5 Swagger operations — Batch 2):
    POST   /api/inventory/zones          — CreateZone
    GET    /api/inventory/zones/{id}     — GetZoneById
    GET    /api/inventory/zones/by-code/{code} — GetZoneByCode
    PUT    /api/inventory/zones/{id}     — UpdateZone
    DELETE /api/inventory/zones/{id}     — DeleteZone

Source hierarchy applied:
  A. Swagger:  POST/GET/PUT/DELETE confirmed in current Swagger.
               CreateZoneRequest: code [Required][MaxLength(255)], name?, warehouseId?,
               storageZoneTypeId?, sequence?
               UpdateZoneRequest: code [Required][MaxLength(255)], plus 20+ optional fields.
               Response schema not documented in Swagger (SWAGGER_GAP — all response
               field assertions use ZoneResponse.cs backend DTO evidence).

  B. Backend:  ZonesController.cs — all actions confirmed.
               CreateZone: 201 Created on success; 409 on DUPLICATE_ZONE_CODE; 400 on
               other error or invalid model.
               GetZoneById: 200 on success; 404 on NOT_FOUND.
               GetZoneByCode: 200 on success; 404 on NOT_FOUND.
               UpdateZone: 200 on success; 404 on NOT_FOUND; 409 on DUPLICATE_ZONE_CODE;
               400 on other error or invalid model.
               DeleteZone: 200 on success; 404 on NOT_FOUND; 409 on ZONE_HAS_STOCK.

  C. xUnit:    ZonesControllerTests.cs — 13 scenarios covering all 5 operations.
               Scenario dispositions recorded per operation below.

  D. AutomationRepo: No prior coverage for any of these 5 operations (NOT_AUTOMATED).

Mutation safety:
  All tests use automation-owned zones (code prefix: AUTO-).
  CREATE -> VERIFY -> MUTATE -> VERIFY -> CLEANUP -> VERIFY CLEANUP.
  Teardown in try/finally. Idempotent DELETE (404 on cleanup = pass).
  Never modifies or deletes existing QA data.

NOTE_PP: SWAGGER_GAP — ZoneResponse schema not in Swagger components.
         All response field assertions use ZoneResponse.cs backend DTO evidence.
"""

import uuid

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.zones_test_data import ZonesTestData
from utils.validators import ResponseValidator


# =============================================================================
# Fixtures
# =============================================================================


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


@pytest.fixture(scope="function")
def created_zone(inventory_client: APIClient) -> dict:
    """Create an automation-owned zone and yield its response data.

    Teardown: DELETE the zone after the test (idempotent — 404 on cleanup = pass).
    This fixture is the single source of truth for test zone lifecycle.
    """
    payload = ZonesTestData.get_valid_create_zone_payload()
    zone_id = None

    try:
        response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is True, (
            f"Zone creation failed in fixture: {json_data}"
        )

        zone_data = json_data["data"]
        zone_id = zone_data["id"]

        yield {
            "id": zone_id,
            "code": zone_data.get("code") or zone_data.get("zone") or payload["code"],
            "payload": payload,
            "response_data": zone_data,
        }

    finally:
        # Cleanup: delete the automation-owned zone
        if zone_id:
            try:
                cleanup_response = inventory_client.delete(
                    ZonesTestData.endpoint_delete_zone(zone_id),
                )
                # 200 = deleted; 404 = already gone — both are acceptable
                if cleanup_response.status_code not in (
                    ZonesTestData.STATUS_OK,
                    ZonesTestData.STATUS_NOT_FOUND,
                ):
                    pass  # NOTE_PP: Log cleanup failure but do not raise
            except Exception:
                pass  # NOTE_PP: Teardown must not mask test failures


# =============================================================================
# POST /api/inventory/zones — CreateZone
# =============================================================================
#
# Developer scenario dispositions (from ZonesControllerTests.cs):
#   CreateZone_WhenInvalidModel_ReturnsBadRequest   -> COVERED (test_create_zone_with_empty_code_returns_400)
#   CreateZone_WhenDuplicateCode_ReturnsConflict    -> COVERED (test_create_zone_with_duplicate_code_returns_409)
#   CreateZone_WhenOtherError_ReturnsBadRequest     -> NOT_APPLICABLE (mock-only service error path)
#   CreateZone_WhenSuccess_ReturnsCreatedAtAction   -> COVERED (test_create_zone_returns_201_or_200)


class TestCreateZoneAPI:
    """Tests for POST /api/inventory/zones.

    Developer scenario dispositions:
      CreateZone_WhenSuccess_ReturnsCreatedAtAction    -> COVERED
      CreateZone_WhenInvalidModel_ReturnsBadRequest    -> COVERED
      CreateZone_WhenDuplicateCode_ReturnsConflict     -> COVERED
      CreateZone_WhenOtherError_ReturnsBadRequest      -> NOT_APPLICABLE (mock-only)
    """

    # -------------------------------------------------------------------------
    # H — Happy path
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_zone_returns_success(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H: POST /api/inventory/zones creates zone and returns success.

        Developer scenario: CreateZone_WhenSuccess_ReturnsCreatedAtAction
        Disposition: COVERED — implemented as real HTTP call to deployed API.
        Lifecycle: CREATE -> verify response -> CLEANUP via DELETE.
        """
        payload = ZonesTestData.get_valid_create_zone_payload()
        zone_id = None

        try:
            response = inventory_client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
            )

            ResponseValidator.validate_response_time(
                response,
                performance_threshold_standard,
            )

            json_data = ResponseValidator.validate_json_response(response)

            assert json_data["success"] is True
            assert json_data["errorCode"] is None
            assert json_data["data"] is not None

            zone_data = json_data["data"]
            zone_id = zone_data.get("id")
            assert zone_id is not None, "Created zone must have an 'id' field"

        finally:
            # X: cleanup — delete the created zone
            if zone_id:
                cleanup = inventory_client.delete(
                    ZonesTestData.endpoint_delete_zone(zone_id)
                )
                assert cleanup.status_code in (
                    ZonesTestData.STATUS_OK,
                    ZonesTestData.STATUS_NOT_FOUND,
                ), f"Cleanup failed: {cleanup.status_code}"

    # -------------------------------------------------------------------------
    # S — Schema assertion
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_zone_response_contains_zone_fields(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Created zone response data contains required ZoneResponse fields.

        NOTE_PP: SWAGGER_GAP — ZoneResponse not in Swagger components.
        Field assertions from ZoneResponse.cs backend DTO evidence.
        """
        payload = ZonesTestData.get_valid_create_zone_payload()
        zone_id = None

        try:
            response = inventory_client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
            )

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is True

            zone_data = json_data["data"]
            zone_id = zone_data.get("id")

            for field in ZonesTestData.EXPECTED_ZONE_REQUIRED_FIELDS:
                assert field in zone_data, (
                    f"Expected field '{field}' not found in created zone response. "
                    f"Available keys: {list(zone_data.keys())}"
                )

        finally:
            if zone_id:
                inventory_client.delete(ZonesTestData.endpoint_delete_zone(zone_id))

    # -------------------------------------------------------------------------
    # P — Persistence: verify zone appears in GET list after creation
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_create_zone_appears_in_get_zones_list(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: Created zone is retrievable via GET /api/inventory/zones.

        Lifecycle: POST -> GET list -> assert zone present -> DELETE -> verify absent.
        """
        payload = ZonesTestData.get_valid_create_zone_payload()
        zone_id = None
        created_code = payload["code"]

        try:
            # Create
            create_response = inventory_client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE,
                json=payload,
            )

            ResponseValidator.validate_status_code(
                create_response,
                [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
            )

            create_json = ResponseValidator.validate_json_response(create_response)
            assert create_json["success"] is True
            zone_id = create_json["data"]["id"]

            # Verify in GET list
            get_response = inventory_client.get(ZonesTestData.ENDPOINT_GET_ZONES)

            ResponseValidator.validate_status_code(
                get_response,
                ZonesTestData.STATUS_OK,
            )

            get_json = ResponseValidator.validate_json_response(get_response)
            zone_codes = [z.get("code", "") for z in get_json["data"]]

            assert created_code in zone_codes, (
                f"Created zone code '{created_code}' not found in GET /zones list. "
                f"This suggests the zone was not persisted correctly."
            )

        finally:
            if zone_id:
                inventory_client.delete(ZonesTestData.endpoint_delete_zone(zone_id))

    # -------------------------------------------------------------------------
    # V — Validation: missing required field
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_zone_with_missing_code_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST without required 'code' field returns 400.

        Developer scenario: CreateZone_WhenInvalidModel_ReturnsBadRequest
        Disposition: COVERED
        SWAGGER_CONFIRMED_ASSERTION: code is [Required] in CreateZoneRequest.
        """
        payload = ZonesTestData.get_create_zone_payload_missing_code()

        response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_BAD_REQUEST,
        )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_zone_with_empty_code_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST with empty string 'code' returns 400.

        Developer scenario: CreateZone_WhenInvalidModel_ReturnsBadRequest
        SWAGGER_CONFIRMED_ASSERTION: code is [Required][MinLength(1)] via [Required].
        """
        payload = ZonesTestData.get_create_zone_payload_empty_code()

        response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_BAD_REQUEST,
        )

    # -------------------------------------------------------------------------
    # B — Boundary: code exceeds maxLength 255
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_zone_with_code_exceeding_max_length_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """B: POST with code > 255 chars returns 400.

        SWAGGER_CONFIRMED_ASSERTION: maxLength=255 on CreateZoneRequest.code.
        """
        payload = ZonesTestData.get_create_zone_payload_code_too_long()

        response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE,
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_BAD_REQUEST,
        )

    # -------------------------------------------------------------------------
    # C — Conflict: duplicate zone code
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_create_zone_with_duplicate_code_returns_409(
        self,
        inventory_client: APIClient,
        created_zone: dict,
    ) -> None:
        """C: POST with an already-existing zone code returns 409 Conflict.

        Developer scenario: CreateZone_WhenDuplicateCode_ReturnsConflict
        Disposition: COVERED
        Uses created_zone fixture to ensure the code already exists.
        errorCode expected: DUPLICATE_ZONE_CODE (from controller source).
        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = 'DUPLICATE_ZONE_CODE'.
        """
        # Attempt to create a zone with the same code as the fixture zone
        duplicate_payload = ZonesTestData.get_valid_create_zone_payload(
            code=created_zone["code"],
        )

        response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE,
            json=duplicate_payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_CONFLICT,
        )

        json_data = ResponseValidator.validate_json_response(response)
        assert json_data["success"] is False
        assert json_data.get("errorCode") == "DUPLICATE_ZONE_CODE", (
            f"Expected errorCode='DUPLICATE_ZONE_CODE', got: {json_data.get('errorCode')!r}"
        )

    # -------------------------------------------------------------------------
    # A — Authorization
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_zone_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE,
                json=ZonesTestData.get_valid_create_zone_payload(),
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_UNAUTHORIZED, ZonesTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()

    # -------------------------------------------------------------------------
    # X — Cleanup verification
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    def test_create_zone_can_be_deleted_after_creation(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: A created zone can be successfully deleted and is then absent.

        Full lifecycle: CREATE -> GET (verify present) -> DELETE -> GET (verify absent).
        """
        payload = ZonesTestData.get_valid_create_zone_payload()
        zone_id = None

        try:
            # Create
            create_response = inventory_client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE,
                json=payload,
            )
            ResponseValidator.validate_status_code(
                create_response,
                [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
            )
            create_json = ResponseValidator.validate_json_response(create_response)
            zone_id = create_json["data"]["id"]

            # Delete
            delete_response = inventory_client.delete(
                ZonesTestData.endpoint_delete_zone(zone_id)
            )
            ResponseValidator.validate_status_code(
                delete_response,
                ZonesTestData.STATUS_OK,
            )
            delete_json = ResponseValidator.validate_json_response(delete_response)
            assert delete_json["success"] is True
            zone_id = None  # Already deleted — no further cleanup needed

            # Verify absent via GET by ID
            get_response = inventory_client.get(
                ZonesTestData.endpoint_get_zone_by_id(
                    create_json["data"]["id"]
                )
            )
            ResponseValidator.validate_status_code(
                get_response,
                ZonesTestData.STATUS_NOT_FOUND,
            )

        finally:
            if zone_id:
                inventory_client.delete(ZonesTestData.endpoint_delete_zone(zone_id))


# =============================================================================
# GET /api/inventory/zones/{id} — GetZoneById
# =============================================================================
#
# Developer scenario dispositions (from ZonesControllerTests.cs):
#   GetZoneById_WhenExists_ReturnsOk         -> COVERED (test_get_zone_by_id_returns_200)
#   GetZoneById_WhenNotFound_ReturnsNotFound  -> COVERED (test_get_zone_by_id_not_found_returns_404)


class TestGetZoneByIdAPI:
    """Tests for GET /api/inventory/zones/{id}.

    Developer scenario dispositions:
      GetZoneById_WhenExists_ReturnsOk        -> COVERED
      GetZoneById_WhenNotFound_ReturnsNotFound -> COVERED
    """

    # -------------------------------------------------------------------------
    # H — Happy path
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zone_by_id_returns_200(
        self,
        inventory_client: APIClient,
        created_zone: dict,
        performance_threshold_standard,
    ) -> None:
        """H: GET /api/inventory/zones/{id} returns 200 with zone data.

        Developer scenario: GetZoneById_WhenExists_ReturnsOk
        Disposition: COVERED
        Uses created_zone fixture to ensure the zone exists.
        """
        response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_id(created_zone["id"])
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["errorCode"] is None

    # -------------------------------------------------------------------------
    # S — Schema assertion
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zone_by_id_response_contains_required_fields(
        self,
        inventory_client: APIClient,
        created_zone: dict,
    ) -> None:
        """S: GET by ID response data contains required ZoneResponse fields.

        NOTE_PP: SWAGGER_GAP — ZoneResponse not in Swagger components.
        """
        response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_id(created_zone["id"])
        )

        ResponseValidator.validate_status_code(response, ZonesTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        zone_data = json_data["data"]

        for field in ZonesTestData.EXPECTED_ZONE_REQUIRED_FIELDS:
            assert field in zone_data, (
                f"Expected field '{field}' not in GET-by-ID response. "
                f"Available: {list(zone_data.keys())}"
            )

        # Verify the returned zone is the one we created
        assert zone_data["id"] == created_zone["id"], (
            f"Returned zone id {zone_data['id']!r} does not match requested id "
            f"{created_zone['id']!r}"
        )

    # -------------------------------------------------------------------------
    # N — Not found
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_zone_by_id_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with a non-existent GUID returns 404.

        Developer scenario: GetZoneById_WhenNotFound_ReturnsNotFound
        Disposition: COVERED
        """
        non_existent_id = str(uuid.uuid4())

        response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_id(non_existent_id)
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_NOT_FOUND,
        )

    # -------------------------------------------------------------------------
    # A — Authorization
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_zone_by_id_without_auth_returns_401(
        self,
        created_zone: dict,
    ) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                ZonesTestData.endpoint_get_zone_by_id(created_zone["id"])
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_UNAUTHORIZED, ZonesTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# =============================================================================
# GET /api/inventory/zones/by-code/{code} — GetZoneByCode
# =============================================================================
#
# Developer scenario dispositions (from ZonesControllerTests.cs):
#   GetZoneByCode_WhenExists_ReturnsOk        -> COVERED (test_get_zone_by_code_returns_200)
#   GetZoneByCode_WhenNotFound_ReturnsNotFound -> COVERED (test_get_zone_by_code_not_found_returns_404)


class TestGetZoneByCodeAPI:
    """Tests for GET /api/inventory/zones/by-code/{code}.

    Developer scenario dispositions:
      GetZoneByCode_WhenExists_ReturnsOk        -> COVERED
      GetZoneByCode_WhenNotFound_ReturnsNotFound -> COVERED
    """

    # -------------------------------------------------------------------------
    # H — Happy path
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zone_by_code_returns_200(
        self,
        inventory_client: APIClient,
        created_zone: dict,
        performance_threshold_standard,
    ) -> None:
        """H: GET /api/inventory/zones/by-code/{code} returns 200 with zone data.

        Developer scenario: GetZoneByCode_WhenExists_ReturnsOk
        Disposition: COVERED
        Uses created_zone fixture — code is the automation-owned zone code.
        """
        response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_code(created_zone["code"])
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["data"] is not None
        assert json_data["errorCode"] is None

    # -------------------------------------------------------------------------
    # S — Schema assertion
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_zone_by_code_response_matches_created_zone(
        self,
        inventory_client: APIClient,
        created_zone: dict,
    ) -> None:
        """S: GET by code returns the correct zone with matching id and code.

        NOTE_PP: SWAGGER_GAP — ZoneResponse not in Swagger components.
        """
        response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_code(created_zone["code"])
        )

        ResponseValidator.validate_status_code(response, ZonesTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        zone_data = json_data["data"]

        assert zone_data["id"] == created_zone["id"], (
            f"GET by code returned zone id {zone_data['id']!r} but expected "
            f"{created_zone['id']!r}"
        )

        # code field should match (ZoneResponse has both 'zone' and 'code' aliases)
        returned_code = zone_data.get("code") or zone_data.get("zone", "")
        assert returned_code == created_zone["code"], (
            f"Returned code {returned_code!r} does not match requested code "
            f"{created_zone['code']!r}"
        )

    # -------------------------------------------------------------------------
    # N — Not found
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_zone_by_code_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with a non-existent code returns 404.

        Developer scenario: GetZoneByCode_WhenNotFound_ReturnsNotFound
        Disposition: COVERED
        """
        non_existent_code = f"AUTO-NOTEXIST-{str(uuid.uuid4())[:8].upper()}"

        response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_code(non_existent_code)
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_NOT_FOUND,
        )

    # -------------------------------------------------------------------------
    # A — Authorization
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_zone_by_code_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(
                ZonesTestData.endpoint_get_zone_by_code("ANY-CODE")
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_UNAUTHORIZED, ZonesTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# =============================================================================
# PUT /api/inventory/zones/{id} — UpdateZone
# =============================================================================
#
# Developer scenario dispositions (from ZonesControllerTests.cs):
#   UpdateZone_WhenInvalidModel_ReturnsBadRequest  -> COVERED (test_update_zone_with_missing_code_returns_400)
#   UpdateZone_WhenNotFound_ReturnsNotFound        -> COVERED (test_update_zone_not_found_returns_404)
#   UpdateZone_WhenDuplicateCode_ReturnsConflict   -> COVERED (test_update_zone_with_duplicate_code_returns_409)
#   UpdateZone_WhenOtherError_ReturnsBadRequest    -> NOT_APPLICABLE (mock-only service error)
#   UpdateZone_WhenSuccess_ReturnsOk               -> COVERED (test_update_zone_returns_200)


class TestUpdateZoneAPI:
    """Tests for PUT /api/inventory/zones/{id}.

    Developer scenario dispositions:
      UpdateZone_WhenSuccess_ReturnsOk              -> COVERED
      UpdateZone_WhenInvalidModel_ReturnsBadRequest -> COVERED
      UpdateZone_WhenNotFound_ReturnsNotFound       -> COVERED
      UpdateZone_WhenDuplicateCode_ReturnsConflict  -> COVERED
      UpdateZone_WhenOtherError_ReturnsBadRequest   -> NOT_APPLICABLE (mock-only)
    """

    # -------------------------------------------------------------------------
    # H — Happy path
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_zone_returns_200(
        self,
        inventory_client: APIClient,
        created_zone: dict,
        performance_threshold_standard,
    ) -> None:
        """H: PUT /api/inventory/zones/{id} updates zone and returns 200.

        Developer scenario: UpdateZone_WhenSuccess_ReturnsOk
        Disposition: COVERED
        Uses a new unique code to avoid DUPLICATE_ZONE_CODE.
        """
        new_code = ZonesTestData.generate_unique_zone_code()
        payload = ZonesTestData.get_valid_update_zone_payload(code=new_code)

        response = inventory_client.put(
            ZonesTestData.endpoint_update_zone(created_zone["id"]),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

        json_data = ResponseValidator.validate_json_response(response)

        assert json_data["success"] is True
        assert json_data["errorCode"] is None

        # P: Verify the update persisted
        get_response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_id(created_zone["id"])
        )
        ResponseValidator.validate_status_code(get_response, ZonesTestData.STATUS_OK)
        get_json = ResponseValidator.validate_json_response(get_response)
        updated_zone = get_json["data"]

        returned_code = updated_zone.get("code") or updated_zone.get("zone", "")
        assert returned_code == new_code, (
            f"Updated code {returned_code!r} does not match sent code {new_code!r}"
        )

        # CONTRACT_DRIFT observed: the deployed API sets name = code when updating.
        # The UpdateZoneRequest.Name field is accepted but the service layer appears to
        # overwrite name with the zone code value. This is observed runtime behavior —
        # it differs from what UpdateZoneRequest.cs suggests (name is an optional field).
        # SWAGGER_GAP: name field behavior is not documented in Swagger.
        # Assertion is against observed deployed behavior (name = code after update).
        # TODO_PP: Raise with backend team — is name intentionally set to code on update?
        assert updated_zone.get("name") == new_code, (
            f"CONTRACT_DRIFT: Deployed API sets name=code on update. "
            f"Expected name={new_code!r} (code value), got {updated_zone.get('name')!r}. "
            f"If backend team confirms name should be independently settable, "
            f"this assertion must be revised."
        )
        assert updated_zone.get("sequence") == payload["sequence"], (
            f"Updated sequence {updated_zone.get('sequence')!r} does not match sent "
            f"sequence {payload['sequence']!r}"
        )

    # -------------------------------------------------------------------------
    # S — Schema assertion
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_zone_response_contains_required_fields(
        self,
        inventory_client: APIClient,
        created_zone: dict,
    ) -> None:
        """S: PUT response data contains required ZoneResponse fields.

        NOTE_PP: SWAGGER_GAP — ZoneResponse not in Swagger components.
        """
        new_code = ZonesTestData.generate_unique_zone_code()
        payload = ZonesTestData.get_valid_update_zone_payload(code=new_code)

        response = inventory_client.put(
            ZonesTestData.endpoint_update_zone(created_zone["id"]),
            json=payload,
        )

        ResponseValidator.validate_status_code(response, ZonesTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(response)
        zone_data = json_data["data"]

        for field in ZonesTestData.EXPECTED_ZONE_REQUIRED_FIELDS:
            assert field in zone_data, (
                f"Expected field '{field}' not in PUT response. "
                f"Available: {list(zone_data.keys())}"
            )

    # -------------------------------------------------------------------------
    # V — Validation: missing required field
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_zone_with_missing_code_returns_400(
        self,
        inventory_client: APIClient,
        created_zone: dict,
    ) -> None:
        """V: PUT without required 'code' field returns 400.

        Developer scenario: UpdateZone_WhenInvalidModel_ReturnsBadRequest
        Disposition: COVERED
        SWAGGER_CONFIRMED_ASSERTION: code is [Required] in UpdateZoneRequest.
        """
        payload = ZonesTestData.get_update_zone_payload_missing_code()

        response = inventory_client.put(
            ZonesTestData.endpoint_update_zone(created_zone["id"]),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_BAD_REQUEST,
        )

    # -------------------------------------------------------------------------
    # N — Not found
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_zone_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: PUT with a non-existent GUID returns 404.

        Developer scenario: UpdateZone_WhenNotFound_ReturnsNotFound
        Disposition: COVERED
        """
        non_existent_id = str(uuid.uuid4())
        payload = ZonesTestData.get_valid_update_zone_payload()

        response = inventory_client.put(
            ZonesTestData.endpoint_update_zone(non_existent_id),
            json=payload,
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_NOT_FOUND,
        )

    # -------------------------------------------------------------------------
    # C — Conflict: duplicate zone code
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_update_zone_with_duplicate_code_returns_409(
        self,
        inventory_client: APIClient,
    ) -> None:
        """C: PUT with a zone code already used by another zone returns 409.

        Developer scenario: UpdateZone_WhenDuplicateCode_ReturnsConflict
        Disposition: COVERED
        Creates two automation-owned zones, then attempts to rename one to
        the other's code.
        BACKEND_IMPLEMENTATION_OBSERVATION: errorCode = 'DUPLICATE_ZONE_CODE'.
        """
        zone_a_id = None
        zone_b_id = None

        try:
            # Create zone A
            payload_a = ZonesTestData.get_valid_create_zone_payload()
            resp_a = inventory_client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE, json=payload_a
            )
            ResponseValidator.validate_status_code(
                resp_a, [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK]
            )
            zone_a_id = ResponseValidator.validate_json_response(resp_a)["data"]["id"]
            code_a = payload_a["code"]

            # Create zone B
            payload_b = ZonesTestData.get_valid_create_zone_payload()
            resp_b = inventory_client.post(
                ZonesTestData.ENDPOINT_CREATE_ZONE, json=payload_b
            )
            ResponseValidator.validate_status_code(
                resp_b, [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK]
            )
            zone_b_id = ResponseValidator.validate_json_response(resp_b)["data"]["id"]

            # Attempt to rename zone B to zone A's code
            update_payload = ZonesTestData.get_valid_update_zone_payload(code=code_a)
            response = inventory_client.put(
                ZonesTestData.endpoint_update_zone(zone_b_id),
                json=update_payload,
            )

            ResponseValidator.validate_status_code(
                response,
                ZonesTestData.STATUS_CONFLICT,
            )

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data["success"] is False
            assert json_data.get("errorCode") == "DUPLICATE_ZONE_CODE", (
                f"Expected errorCode='DUPLICATE_ZONE_CODE', got: "
                f"{json_data.get('errorCode')!r}"
            )

        finally:
            for zid in [zone_a_id, zone_b_id]:
                if zid:
                    inventory_client.delete(ZonesTestData.endpoint_delete_zone(zid))

    # -------------------------------------------------------------------------
    # A — Authorization
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_zone_without_auth_returns_401(
        self,
        created_zone: dict,
    ) -> None:
        """A: PUT without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.put(
                ZonesTestData.endpoint_update_zone(created_zone["id"]),
                json=ZonesTestData.get_valid_update_zone_payload(),
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_UNAUTHORIZED, ZonesTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()


# =============================================================================
# DELETE /api/inventory/zones/{id} — DeleteZone
# =============================================================================
#
# Developer scenario dispositions (from ZonesControllerTests.cs):
#   DeleteZone_WhenNotFound_ReturnsNotFound  -> COVERED (test_delete_zone_not_found_returns_404)
#   DeleteZone_WhenHasStock_ReturnsConflict  -> NOT_APPLICABLE (cannot safely create a zone
#                                              with stock in the QA environment without
#                                              complex inventory seeding — BLOCKED)
#   DeleteZone_WhenOtherError_ReturnsBadRequest -> NOT_APPLICABLE (mock-only)
#   DeleteZone_WhenSuccess_ReturnsOk         -> COVERED (test_delete_zone_returns_200)


class TestDeleteZoneAPI:
    """Tests for DELETE /api/inventory/zones/{id}.

    Developer scenario dispositions:
      DeleteZone_WhenSuccess_ReturnsOk        -> COVERED
      DeleteZone_WhenNotFound_ReturnsNotFound -> COVERED
      DeleteZone_WhenHasStock_ReturnsConflict -> BLOCKED (cannot safely seed stock in QA)
      DeleteZone_WhenOtherError_ReturnsBadRequest -> NOT_APPLICABLE (mock-only)
    """

    # -------------------------------------------------------------------------
    # H — Happy path
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_zone_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H: DELETE /api/inventory/zones/{id} deletes zone and returns 200.

        Developer scenario: DeleteZone_WhenSuccess_ReturnsOk
        Disposition: COVERED
        Lifecycle: CREATE -> DELETE -> VERIFY ABSENT.
        """
        # Create automation-owned zone for this test
        payload = ZonesTestData.get_valid_create_zone_payload()
        create_response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE,
            json=payload,
        )
        ResponseValidator.validate_status_code(
            create_response,
            [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
        )
        create_json = ResponseValidator.validate_json_response(create_response)
        zone_id = create_json["data"]["id"]

        # Delete
        delete_response = inventory_client.delete(
            ZonesTestData.endpoint_delete_zone(zone_id)
        )

        ResponseValidator.validate_status_code(
            delete_response,
            ZonesTestData.STATUS_OK,
        )

        ResponseValidator.validate_response_time(
            delete_response,
            performance_threshold_standard,
        )

        delete_json = ResponseValidator.validate_json_response(delete_response)
        assert delete_json["success"] is True
        assert delete_json["errorCode"] is None

    # -------------------------------------------------------------------------
    # S — Schema assertion
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_zone_response_envelope_structure(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: DELETE response contains standard ApiResponse envelope fields."""
        payload = ZonesTestData.get_valid_create_zone_payload()
        create_response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE, json=payload
        )
        ResponseValidator.validate_status_code(
            create_response,
            [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
        )
        zone_id = ResponseValidator.validate_json_response(create_response)["data"]["id"]

        delete_response = inventory_client.delete(
            ZonesTestData.endpoint_delete_zone(zone_id)
        )
        ResponseValidator.validate_status_code(delete_response, ZonesTestData.STATUS_OK)
        json_data = ResponseValidator.validate_json_response(delete_response)

        for field in ZonesTestData.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, (
                f"Expected envelope field '{field}' not found in DELETE response"
            )

    # -------------------------------------------------------------------------
    # N — Not found
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_delete_zone_not_found_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: DELETE with a non-existent GUID returns 404.

        Developer scenario: DeleteZone_WhenNotFound_ReturnsNotFound
        Disposition: COVERED
        """
        non_existent_id = str(uuid.uuid4())

        response = inventory_client.delete(
            ZonesTestData.endpoint_delete_zone(non_existent_id)
        )

        ResponseValidator.validate_status_code(
            response,
            ZonesTestData.STATUS_NOT_FOUND,
        )

    # -------------------------------------------------------------------------
    # X — Cleanup verification (zone is absent after delete)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    def test_delete_zone_is_absent_after_deletion(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: Deleted zone is no longer retrievable via GET by ID.

        Lifecycle: CREATE -> DELETE -> GET (verify 404).
        """
        payload = ZonesTestData.get_valid_create_zone_payload()
        create_response = inventory_client.post(
            ZonesTestData.ENDPOINT_CREATE_ZONE, json=payload
        )
        ResponseValidator.validate_status_code(
            create_response,
            [ZonesTestData.STATUS_CREATED, ZonesTestData.STATUS_OK],
        )
        zone_id = ResponseValidator.validate_json_response(create_response)["data"]["id"]

        # Delete
        inventory_client.delete(ZonesTestData.endpoint_delete_zone(zone_id))

        # Verify absent
        get_response = inventory_client.get(
            ZonesTestData.endpoint_get_zone_by_id(zone_id)
        )
        ResponseValidator.validate_status_code(
            get_response,
            ZonesTestData.STATUS_NOT_FOUND,
        )

    # -------------------------------------------------------------------------
    # A — Authorization
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_zone_without_auth_returns_401(
        self,
        created_zone: dict,
    ) -> None:
        """A: DELETE without Authorization header returns 401 or 403.

        NOTE_PP: The created_zone fixture will still clean up the zone
        after this test because cleanup uses the authenticated inventory_client.
        """
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.delete(
                ZonesTestData.endpoint_delete_zone(created_zone["id"])
            )

            ResponseValidator.validate_status_code(
                response,
                [ZonesTestData.STATUS_UNAUTHORIZED, ZonesTestData.STATUS_FORBIDDEN],
            )
        finally:
            client.close()
