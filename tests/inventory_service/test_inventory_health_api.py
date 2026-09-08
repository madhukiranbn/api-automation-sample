"""
Test cases for Inventory Service root health endpoint (Batch 9).

Operation covered (1 Swagger operation):
    GET /   — Inventory Service liveness check

Key:
    inventory|GET|

Source hierarchy applied:
  A. Swagger:
       GET /
         responses: 200; body: "Inventory Service is running" (bare string)
         No authentication required (public endpoint).

  B. Backend (Program.cs):
       app.MapGet("/", () => Results.Ok("Inventory Service is running"));
       This is a Minimal API route — not an MVC controller action.
       Returns HTTP 200 with a plain string body.

  C. Developer xUnit:
       No xUnit test found for the root health endpoint.
       Scenarios derived from Swagger + backend evidence.
       GetRoot_Returns200WithRunningMessage -> COVERED (H+S)

  D. AutomationRepo: No prior coverage.

NOTE_PP: The GET / endpoint does NOT require authentication.
  This is a liveness check — public by design.
  The response body is a plain string, not JSON.

Mutation safety: Read-only. No mutation, no cleanup required.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryMasterAdminTestData

# Expected response body text
_EXPECTED_BODY = "Inventory Service is running"


# =============================================================================
# Shared fixture
# =============================================================================


@pytest.fixture(scope="function")
def inventory_client() -> APIClient:
    """Authenticated Inventory Service API client — function-scoped fresh token."""
    client = APIClient(base_url=config.base_url_inventory_qa)
    auth_service = AuthService(config.base_url_frontend_qa)
    token = auth_service.generate_token()
    client.set_auth_token(token)

    yield client

    client.close()
    auth_service.close()


# =============================================================================
# GET / — Inventory Service root liveness check
# =============================================================================
#
# Developer scenario dispositions (derived — no xUnit test):
#   GetRoot_Returns200WithRunningMessage -> COVERED (H+S)


@pytest.mark.endpoint("GET /")
@pytest.mark.service("InventoryHealth")
class TestInventoryHealthAPI:
    """Tests for GET / (Inventory Service root liveness endpoint).

    NOTE_PP: This is a Minimal API route (Program.cs), not an MVC controller.
    Returns HTTP 200 with a plain string body — NOT a JSON response.
    No authentication required.

    Developer scenario dispositions (derived):
      GetRoot_Returns200WithRunningMessage -> COVERED (H+S)
    """

    # -------------------------------------------------------------------------
    # H + S — GET / returns 200 with "Inventory Service is running"
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_root_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET / returns 200 with plain string body.

        Developer scenario: GetRoot_Returns200WithRunningMessage
        Disposition: COVERED

        NOTE_PP: Response is a PLAIN STRING, not JSON.
        Confirmed from Program.cs: app.MapGet("/", () => Results.Ok("Inventory Service is running"))
        """
        response = inventory_client.get(_TD.ENDPOINT_HEALTH_ROOT)

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        # S: response body contains the expected running message
        # NOTE_PP: Body is a plain string (may be JSON-encoded as a quoted string).
        body = response.text.strip().strip('"')
        assert _EXPECTED_BODY in body, (
            f"Expected body to contain '{_EXPECTED_BODY}', got: {response.text!r}"
        )

    # -------------------------------------------------------------------------
    # S — GET / does not require authentication (public endpoint)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_root_accessible_without_auth(self) -> None:
        """S: GET / is publicly accessible — no authentication required.

        BACKEND_CONFIRMED: Program.cs uses app.MapGet("/", ...) without [Authorize].
        This is a public liveness check endpoint.
        """
        client = APIClient(base_url=config.base_url_inventory_qa)
        # Deliberately do NOT set any auth token
        try:
            response = client.get(_TD.ENDPOINT_HEALTH_ROOT)
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            body = response.text.strip().strip('"')
            assert _EXPECTED_BODY in body, (
                f"Expected '{_EXPECTED_BODY}' in unauthenticated response, got: {response.text!r}"
            )
        finally:
            client.close()
