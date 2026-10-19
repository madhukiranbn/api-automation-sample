"""
Test cases for Tenant Onboarding Service — Root endpoint.

Batch 4 KEY covered by this file:
  tenant|GET|/

Swagger: https://pickpro-tenant-onboarding-service-qa.azurewebsites.net/swagger/v1/swagger.json
Source: TenantOnboarding.API/Program.cs (READ ONLY)
  app.MapGet("/", () => Results.Ok("Tenant Onboarding Service is running"));
Auth: PUBLIC — no [Authorize]; minimal API endpoint.
Owner: piyush-dev
Branch: piyush-dev
Batch: 4

Backend contract (Program.cs — read-only evidence):
  GET / -> Results.Ok("Tenant Onboarding Service is running")
  Returns HTTP 200 with a plain-text string body (NOT an ApiResponse envelope).

Developer xUnit scenario reconciliation:
  No dedicated root-endpoint xUnit test found. Scenario derived from Program.cs.

NOT_APPLICABLE:
  Auth-required scenario — endpoint is intentionally public (liveness/health probe).
  Query params / path params — none.

Cleanup: NONE — read-only, no mutation.
"""

from collections.abc import Generator

import pytest

from config.settings import config
from services.api_client import APIClient
from services.tenant_auth_service import TenantAuthService


# ======================================================================
# Fixtures
# ======================================================================


@pytest.fixture(scope="module")
def anonymous_client() -> Generator[APIClient, None, None]:
    """
    Unauthenticated Tenant Service API client (module-scoped).

    The root endpoint is public — no Bearer token is attached.
    """
    client = APIClient(base_url=config.base_url_tenant_qa)
    try:
        yield client
    finally:
        client.close()


@pytest.fixture(scope="module")
def authenticated_client() -> Generator[APIClient, None, None]:
    """
    Authenticated Tenant Service API client (module-scoped).

    Used to confirm the root endpoint also returns 200 with a valid token.
    """
    client = APIClient(base_url=config.base_url_tenant_qa)
    auth = TenantAuthService()
    try:
        token = auth.generate_token()
        client.set_auth_token(token)
        yield client
    finally:
        client.close()
        auth.close()


# ======================================================================
# Test class — GET /
# ======================================================================


class TestTenantRootAPI:
    """
    Tests for GET / (Tenant Onboarding Service root/liveness endpoint).

    KEY: tenant|GET|/

    Returns HTTP 200 with the plain-text body "Tenant Onboarding Service is running".
    Public endpoint — no authentication required.
    """

    _EXPECTED_BODY = "Tenant Onboarding Service is running"
    _STATUS_OK = 200

    # ------------------------------------------------------------------
    # H — Happy path
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_root_returns_200(
        self,
        anonymous_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """
        H: GET / returns 200 (public — no auth required).

        Source: Program.cs app.MapGet("/", ...) (read-only evidence).
        """
        response = anonymous_client.get("/")

        assert response.status_code == self._STATUS_OK, (
            f"Expected 200 for GET /, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )

    # ------------------------------------------------------------------
    # S — Schema / contract assertions
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_root_body_contains_running_message(
        self,
        anonymous_client: APIClient,
    ) -> None:
        """
        S: GET / body contains the plain-text running message.

        Source: Results.Ok("Tenant Onboarding Service is running") in Program.cs.
        NOTE_PP: The response is plain text, not an ApiResponse envelope.
        ASP.NET may serialise the string as a JSON string literal, so the
        assertion checks the raw text contains the expected message.
        """
        response = anonymous_client.get("/")

        assert response.status_code == self._STATUS_OK, (
            f"Expected 200 for GET /, got {response.status_code}."
        )
        assert self._EXPECTED_BODY in response.text, (
            f"Expected body to contain '{self._EXPECTED_BODY}', "
            f"got '{response.text[:300]}'"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_root_also_accessible_with_auth_token(
        self,
        authenticated_client: APIClient,
    ) -> None:
        """
        S: GET / also returns 200 when a valid Bearer token is supplied.

        A public endpoint must still succeed for authenticated callers.
        """
        response = authenticated_client.get("/")

        assert response.status_code == self._STATUS_OK, (
            f"Expected 200 for authenticated GET /, got {response.status_code}. "
            f"Response: {response.text[:300]}"
        )
        assert self._EXPECTED_BODY in response.text, (
            f"Expected body to contain '{self._EXPECTED_BODY}', "
            f"got '{response.text[:300]}'"
        )

    # ------------------------------------------------------------------
    # A — Access: publicly accessible without auth
    # ------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    def test_root_is_publicly_accessible(
        self,
        anonymous_client: APIClient,
    ) -> None:
        """
        A: GET / is publicly accessible without any Authorization header.

        The root endpoint is a liveness/health probe — it must NOT require auth.
        Asserts the unauthenticated request succeeds (does NOT return 401/403).
        """
        response = anonymous_client.get("/")

        assert response.status_code == self._STATUS_OK, (
            f"Expected 200 for unauthenticated GET / (public endpoint), "
            f"got {response.status_code}. Response: {response.text[:300]}"
        )
        assert response.status_code not in (401, 403), (
            "Root endpoint must be public — must not require authentication."
        )
