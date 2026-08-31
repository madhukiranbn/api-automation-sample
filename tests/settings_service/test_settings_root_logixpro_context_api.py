"""
Settings Service — Root endpoint + LogixPro Context API tests.

Swagger KEYs covered:
  1. settings|GET|            (root endpoint — minimal API, public)
  2. settings|GET|/api/workstations/by-code/{workstationcode}/logixpro-context

Both endpoints are PUBLIC (no auth required):
  - Root:              app.MapGet("/", ...) — no [Authorize]
  - logixpro-context:  [AllowAnonymous] on action method
"""
import pytest
from uuid import uuid4

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.settings_service.settings_root_logixpro_test_data import (
    SettingsRootLogixProTestData as TD,
)


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="function")
def settings_client():
    """Authenticated Settings Service client."""
    auth = AuthService(config.base_url_frontend_qa)
    token = auth.generate_token()
    client = APIClient(base_url=config.base_url_settings_qa)
    client.session.headers.update({"Authorization": f"Bearer {token}"})
    return client


@pytest.fixture(scope="function")
def anonymous_client():
    """Unauthenticated Settings Service client — no Authorization header."""
    client = APIClient(base_url=config.base_url_settings_qa)
    client.session.headers.pop("Authorization", None)
    return client


@pytest.fixture(scope="function")
def disposable_logixpro_workstation(settings_client):
    """
    Creates an automation-owned LogixPro workstation (isLogixProWS=True),
    yields the workstationCode, and deletes it in teardown.

    POST /api/workstations returns 201 with data.id (UUID string).
    """
    payload = TD.get_logixpro_workstation_payload()
    create_resp = settings_client.post(TD.ENDPOINT_WORKSTATIONS, json=payload)
    assert create_resp.status_code == TD.STATUS_CREATED, (
        f"Fixture setup failed: POST /api/workstations returned "
        f"{create_resp.status_code}: {create_resp.text[:300]}"
    )
    json_data = create_resp.json()
    workstation_id = json_data["data"]["id"]
    workstation_code = payload["workstationCode"]
    yield workstation_code
    # Teardown — always delete the automation-owned workstation
    try:
        settings_client.delete(TD.get_delete_workstation_endpoint(workstation_id))
    except Exception:
        pass  # Best-effort cleanup; do not mask test failures


# ===========================================================================
# Class 1 — Settings Root Endpoint
# ===========================================================================

@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.service("Settings")
@pytest.mark.endpoint("GET /")
class TestSettingsRootAPI:
    """
    Tests for the minimal-API root endpoint:
        GET /
    Returns HTTP 200 with plain-text body "Settings Service is running".
    This endpoint is PUBLIC — no authentication required.
    """

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_settings_root_returns_200(self, anonymous_client):
        """H — Root endpoint returns HTTP 200 without authentication."""
        resp = anonymous_client.get(TD.ENDPOINT_ROOT)
        assert resp.status_code == TD.STATUS_OK, (
            f"Expected 200, got {resp.status_code}: {resp.text[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_settings_root_body_contains_running_message(self, anonymous_client):
        """S — Response body contains the expected running message."""
        resp = anonymous_client.get(TD.ENDPOINT_ROOT)
        assert resp.status_code == TD.STATUS_OK
        body = resp.text
        assert TD.ROOT_EXPECTED_BODY in body, (
            f"Expected body to contain '{TD.ROOT_EXPECTED_BODY}', got: {body[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_settings_root_is_publicly_accessible_without_auth(self, anonymous_client):
        """
        A/B — Root endpoint is a public minimal API (no [Authorize]).
        Calling without any Authorization header MUST return 200, not 401/403.
        """
        resp = anonymous_client.get(TD.ENDPOINT_ROOT)
        assert resp.status_code == TD.STATUS_OK, (
            f"Root endpoint must be publicly accessible (200), "
            f"got {resp.status_code}: {resp.text[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_settings_root_authenticated_also_returns_200(self, settings_client):
        """S — Root endpoint also returns 200 when called with a valid Bearer token."""
        resp = settings_client.get(TD.ENDPOINT_ROOT)
        assert resp.status_code == TD.STATUS_OK, (
            f"Expected 200 with auth, got {resp.status_code}: {resp.text[:200]}"
        )


# ===========================================================================
# Class 2 — LogixPro Context Endpoint
# ===========================================================================

@pytest.mark.api
@pytest.mark.get
@pytest.mark.smoke
@pytest.mark.positive
@pytest.mark.validation
@pytest.mark.service("Settings")
@pytest.mark.endpoint("GET /api/workstations/by-code/{workstationCode}/logixpro-context")
class TestGetLogixProContextAPI:
    """
    Tests for:
        GET /api/workstations/by-code/{workstationCode}/logixpro-context

    Decorated with [AllowAnonymous] — publicly accessible.
    Returns ApiResponse<LogixProContextResponse> with:
        data.workstation  — WorkstationSummaryDto
        data.availableApps — List<AvailableAppDto>
        data.settings     — WorkstationContextSettingsDto
    HTTP 200 for valid LogixPro workstation.
    HTTP 404 for non-existing workstationCode.
    HTTP 403 if workstation is NOT a LogixPro workstation.
    """

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_logixpro_context_returns_200(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """H — Valid LogixPro workstation returns HTTP 200."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK, (
            f"Expected 200, got {resp.status_code}: {resp.text[:300]}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_success_is_true(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — Response envelope has success=True."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        assert json_data.get("success") is True

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_response_envelope_structure(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — Top-level envelope fields are present."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        json_data = resp.json()
        for field in TD.EXPECTED_TOP_LEVEL_FIELDS:
            assert field in json_data, f"Missing top-level field: {field}"

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_data_keys_present(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — data object contains workstation, availableApps, settings."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        data = resp.json().get("data", {})
        for key in TD.EXPECTED_LOGIXPRO_CONTEXT_DATA_KEYS:
            assert key in data, f"Missing data key: {key}"

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_workstation_summary_fields(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — WorkstationSummaryDto fields are present in data.workstation."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        workstation = resp.json().get("data", {}).get("workstation", {})
        assert isinstance(workstation, dict), "data.workstation should be a dict"
        for field in TD.EXPECTED_WORKSTATION_SUMMARY_FIELDS:
            assert field in workstation, (
                f"Missing workstation summary field: {field}"
            )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_workstation_is_logixpro(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — Returned workstation has isLogixProWS=True (we created it that way)."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        workstation = resp.json().get("data", {}).get("workstation", {})
        assert workstation.get("isLogixProWS") is True, (
            "Expected isLogixProWS=True for a LogixPro workstation"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_workstation_code_matches(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — Returned workstationCode matches the requested code."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        workstation = resp.json().get("data", {}).get("workstation", {})
        assert workstation.get("workstationCode") == disposable_logixpro_workstation, (
            f"workstationCode mismatch: expected {disposable_logixpro_workstation}, "
            f"got {workstation.get('workstationCode')}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_available_apps_is_list(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — data.availableApps is a list (may be empty for new workstation)."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        available_apps = resp.json().get("data", {}).get("availableApps")
        assert isinstance(available_apps, list), (
            f"data.availableApps should be a list, got {type(available_apps)}"
        )

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_settings_field_present(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """S — data.settings is present (dict or null)."""
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK
        data = resp.json().get("data", {})
        assert "settings" in data, "data.settings key must be present in response"

    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_logixpro_context_is_publicly_accessible_without_auth(
        self, anonymous_client, disposable_logixpro_workstation
    ):
        """
        A — [AllowAnonymous] endpoint must return 200 without Authorization header.
        Calling without auth MUST NOT return 401/403.
        """
        endpoint = TD.get_logixpro_context_endpoint(disposable_logixpro_workstation)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_OK, (
            f"logixpro-context is [AllowAnonymous] — expected 200 without auth, "
            f"got {resp.status_code}: {resp.text[:200]}"
        )

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_logixpro_context_non_existing_code_returns_404(
        self, anonymous_client
    ):
        """N — Non-existing workstationCode returns HTTP 404."""
        endpoint = TD.get_logixpro_context_endpoint(TD.NON_EXISTING_WORKSTATION_CODE)
        resp = anonymous_client.get(endpoint)
        assert resp.status_code == TD.STATUS_NOT_FOUND, (
            f"Expected 404 for non-existing workstation code, "
            f"got {resp.status_code}: {resp.text[:200]}"
        )
