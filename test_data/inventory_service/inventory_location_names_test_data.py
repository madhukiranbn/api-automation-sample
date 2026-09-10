"""
Test data for Inventory Service Location Names and Locations APIs (V4.1 Inventory Batch 3).

Base URL: config.base_url_inventory_qa

APIs covered:
  GET    /api/inventory/location-names       — list all active location names
  POST   /api/inventory/location-names       — create a new location name
  DELETE /api/inventory/location-names/{id}  — soft-delete a location name by GUID
  GET    /api/inventory/locations            — list all active locations

Swagger contracts:
  POST body (CreateLocationNameRequest):
    name (string, required, minLength: 1, maxLength: 255)
  POST 200: standard envelope { success, data, message, errorCode }
    data: created location name object (id, name, isActive, ...)
  POST 409: Conflict when name already exists
  DELETE 200: standard envelope
  DELETE 404: not found or already soft-deleted
  GET location-names 200: standard envelope, data = list of location name objects
  GET locations 200: standard envelope, data = list of location objects
"""

import uuid


class InventoryLocationNamesTestData:
    """Test data for Inventory location-names and locations APIs."""

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------
    ENDPOINT_LOCATION_NAMES: str = "/api/inventory/location-names"
    ENDPOINT_LOCATIONS: str = "/api/inventory/locations"

    @staticmethod
    def get_location_name_by_id_endpoint(location_name_id: str) -> str:
        """Return GET/DELETE /api/inventory/location-names/{id}."""
        return f"/api/inventory/location-names/{location_name_id}"

    # ------------------------------------------------------------------
    # Status codes
    # ------------------------------------------------------------------
    STATUS_OK: int = 200
    STATUS_CREATED: int = 201  # POST /api/inventory/location-names returns 201 (observed live 2026-08-11; Swagger documents 200 — contract discrepancy)
    STATUS_BAD_REQUEST: int = 400
    STATUS_UNAUTHORIZED: int = 401
    STATUS_FORBIDDEN: int = 403
    STATUS_NOT_FOUND: int = 404
    STATUS_CONFLICT: int = 409

    # ------------------------------------------------------------------
    # Standard envelope fields (used by location-names and locations APIs)
    # ------------------------------------------------------------------
    STANDARD_ENVELOPE_FIELDS: tuple = ("success", "data", "message", "errorCode")

    # ------------------------------------------------------------------
    # Dynamic generators
    # ------------------------------------------------------------------

    @staticmethod
    def unique_location_name() -> str:
        """Return a uniquely-namespaced, automation-owned location name (AUTO_LN_<hex>).

        Swagger: name is required, minLength 1, maxLength 255.
        The AUTO_LN_ prefix ensures it is clearly automation-owned and never
        confused with real QA location names.
        """
        return f"AUTO_LN_{uuid.uuid4().hex[:10]}"

    # ------------------------------------------------------------------
    # POST payload builders
    # ------------------------------------------------------------------

    @staticmethod
    def get_create_location_name_payload(name: str) -> dict:
        """Return a valid POST /api/inventory/location-names request body.

        Swagger: CreateLocationNameRequest — name (string, required, minLength 1, maxLength 255).
        """
        return {"name": name}

    @staticmethod
    def get_create_location_name_payload_missing_name() -> dict:
        """Return a POST payload with name omitted (validation negative case)."""
        return {}

    @staticmethod
    def get_create_location_name_payload_blank_name() -> dict:
        """Return a POST payload with blank name (violates minLength: 1 constraint)."""
        return {"name": ""}
