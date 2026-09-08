"""
Test cases for GET / (root) API.

Current Swagger KEY: order|GET|
Backend: Program.cs: app.MapGet("/", () => Results.Ok("Order Service Running"))
  Anonymous (no [Authorize] attribute — MapGet minimal API, no auth middleware applied).

Response: HTTP 200, body: "Order Service Running" (plain text / JSON string)

Developer test status: NO_DEVELOPER_TEST_FOUND
Scenario source: Program.cs MapGet("/", ...) inline lambda.

Coverage: H (200 + body content), S (body is the expected string).
No auth required for this endpoint — anonymous MapGet.
"""

import pytest

from config.settings import config
from services.api_client import APIClient
from utils.validators import ResponseValidator


@pytest.fixture(scope="function")
def order_service_client() -> APIClient:
    """Create Order Service API client."""
    client = APIClient(base_url=config.base_url)

    yield client

    client.close()


class TestGetOrderServiceRootAPI:
    """Tests for GET / (Order Service root endpoint)."""

    ENDPOINT = "/"

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_root_returns_200(
        self,
        order_service_client,
        performance_threshold_standard,
    ):
        """H: root endpoint returns 200 with the expected body.
        Scenario source: Program.cs — app.MapGet("/", () => Results.Ok("Order Service Running")).
        """
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            200,
        )
        ResponseValidator.validate_response_time(
            response,
            performance_threshold_standard,
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_root_response_body_contains_order_service(
        self,
        order_service_client,
    ):
        """S: root endpoint body contains the expected service identifier string.
        Scenario source: Results.Ok("Order Service Running") -> body is "Order Service Running".
        """
        response = order_service_client.get(self.ENDPOINT)

        ResponseValidator.validate_status_code(
            response,
            200,
        )

        # Body may be a JSON string ("Order Service Running") or plain text.
        body = response.text.strip().strip('"')

        assert body == "Order Service Running", (
            f"Expected exact root response 'Order Service Running', got: {response.text!r}"
        )

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_root_without_auth_still_returns_200(self):
        """B: root endpoint is anonymous — no auth required.
        Scenario source: app.MapGet is not wrapped in [Authorize] — anonymous by design.
        """
        # NOTE_PP: Root GET is anonymous (MapGet minimal API, no auth middleware).
        # Unauthenticated client should still get 200.
        client = APIClient(base_url=config.base_url)
        client.session.headers.pop("Authorization", None)

        try:
            response = client.get(self.ENDPOINT)

            ResponseValidator.validate_status_code(
                response,
                200,
            )
        finally:
            client.close()
