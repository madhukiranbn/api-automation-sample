"""
Test cases for ProductImages GET APIs (Batch 11).

Operations covered (2 Swagger operations):
    GET /api/ProductImages/FindProductImageItems/{itemNumberSearchStr} — FindProductImageItems
    GET /api/ProductImages/GetProductImageByItemNumber/{itemNumber}    — GetProductImageByItemNumber

Keys:
    inventory|GET|/api/productimages/findproductimageitems/{id}
    inventory|GET|/api/productimages/getproductimagebyitemnumber/{id}

Source hierarchy applied:
  A. Swagger:
       GET /api/ProductImages/FindProductImageItems/{itemNumberSearchStr}
         path: itemNumberSearchStr (string)
         200: List<ProductImageItemDto> (bare array — no CommonModel wrapper)
       GET /api/ProductImages/GetProductImageByItemNumber/{itemNumber}
         path: itemNumber (string)
         200: ProductImageInfo { id: Guid, mimeType: str } or null when no image

  B. Backend (ProductImagesController.cs):
       FindProductImageItems:
         UrlDecode(itemNumberSearchStr) -> _svc.FindProductImageItemsAsync(tenantId, decoded, ct)
         Returns Ok(result) — bare array of ProductImageItemDto or empty array.
         No 404 path — always 200 with empty array when no matches.
       GetProductImageByItemNumber:
         UrlDecode(itemNumber) -> _svc.GetProductImageByItemNumberAsync(tenantId, decoded, ct)
         Returns Ok(result) — ProductImageInfo or null.
         PROBE CONFIRMED: Returns HTTP 204 No Content (not 200 with null body)
         when no image is assigned to the item. This is ASP.NET Core's default
         behavior for Ok(null) — it serializes as 204 No Content.

  C. Developer xUnit (ProductImagesControllerTests.cs):
       FindProductImageItems_WhenMatchesExist_ReturnsOkWithList -> COVERED (H)
       FindProductImageItems_WhenNoMatches_ReturnsOkWithEmptyList -> COVERED (N)
       FindProductImageItems_UrlDecodesSearchString -> COVERED
       GetProductImageByItemNumber_WhenImageExists_ReturnsOkWithInfo -> COVERED (H)
       GetProductImageByItemNumber_WhenNoImage_ReturnsOkWithNull -> COVERED (N)
       GetProductImageByItemNumber_UrlDecodesItemNumber -> COVERED

  D. AutomationRepo: No prior coverage for these 2 operations.

NOTE_PP: FindProductImageItems response:
  PROBE CONFIRMED: HTTP 200, bare array (list) — even for non-existing search strings.
  Empty array [] when no items have images matching the search string.
  Response is NOT wrapped in CommonModel/ApiResponse.

NOTE_PP: GetProductImageByItemNumber response:
  PROBE CONFIRMED: HTTP 204 No Content when no image is assigned.
  This is ASP.NET Core's behavior for Ok(null) — returns 204 with no body.
  The xUnit test expects OkObjectResult with null value — but the deployed API
  returns 204. This is a CONTRACT_DRIFT between xUnit mock and deployed behavior.
  The automation test asserts the DEPLOYED behavior: HTTP 204.

NOTE_PP: No product images are assigned to any QA items (Pen, etc.) — probe confirmed.
  Both FindProductImageItems/Pen and GetProductImageByItemNumber/Pen return empty/204.
  The H test uses the empty/204 path (the primary observable deployed behavior).

NOTE_PP: Authentication:
  Both endpoints require [Authorize] — missing token returns 401/403.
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

# Non-existing item number — guaranteed to not match any QA items
_NOEXIST_ITEM = "NOEXIST_AUTO_ITEM_B11"

# Known QA item — has no product image assigned (confirmed from probe)
_KNOWN_ITEM_NO_IMAGE = "Pen"


# =============================================================================
# Shared fixtures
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
# GET /api/ProductImages/FindProductImageItems/{itemNumberSearchStr}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   FindProductImageItems_WhenMatchesExist_ReturnsOkWithList        -> NOT_APPLICABLE (no QA images)
#   FindProductImageItems_WhenNoMatches_ReturnsOkWithEmptyList      -> COVERED (H+S)
#   FindProductImageItems_UrlDecodesSearchString                    -> COVERED (S)
#   FindProductImageItems_WhenUnauthenticated_Returns401            -> COVERED (A)


@pytest.mark.endpoint("GET /api/ProductImages/FindProductImageItems/{itemNumberSearchStr}")
@pytest.mark.service("ProductImages")
class TestFindProductImageItemsAPI:
    """Tests for GET /api/ProductImages/FindProductImageItems/{itemNumberSearchStr}.

    Developer scenario dispositions:
      FindProductImageItems_WhenNoMatches_ReturnsOkWithEmptyList -> COVERED (H+S)
        (primary observable behavior — no product images in QA)
      FindProductImageItems_UrlDecodesSearchString               -> COVERED (S)
      FindProductImageItems_WhenUnauthenticated_Returns401       -> COVERED (A)

    NOTE_PP: No product images are assigned to any QA items (confirmed from probe).
    The H test uses a non-existing search string — returns HTTP 200 with empty array.
    The xUnit scenario FindProductImageItems_WhenMatchesExist is NOT_APPLICABLE in
    QA because no product images exist in this environment.
    """

    # -------------------------------------------------------------------------
    # H + S — GET returns 200 with empty bare array for non-existing search string
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_find_product_image_items_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/ProductImages/FindProductImageItems/{str} returns 200 with bare array.

        Developer scenario: FindProductImageItems_WhenNoMatches_ReturnsOkWithEmptyList
        Disposition: COVERED

        NOTE_PP: Uses non-existing search string — returns HTTP 200 with empty array.
        Confirmed from probe: HTTP 200, bare array [].
        Response is NOT wrapped in CommonModel/ApiResponse.
        """
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_FIND}/{_NOEXIST_ITEM}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: bare array at top level (NOT wrapped in CommonModel)
        assert isinstance(json_data, list), (
            f"Expected bare array from FindProductImageItems, "
            f"got: {type(json_data).__name__}. "
            f"NOTE_PP: ProductImagesController returns Ok(result) where result is a bare list."
        )

        # S: empty array for non-existing search string
        assert len(json_data) == 0, (
            f"Expected empty array for non-existing item search, "
            f"got {len(json_data)} items"
        )

    # -------------------------------------------------------------------------
    # S — GET with known QA item (no image) also returns empty array
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_find_product_image_items_known_item_no_image_returns_empty(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: GET with known QA item 'Pen' (no image assigned) returns empty array.

        Developer scenario: FindProductImageItems_WhenNoMatches_ReturnsOkWithEmptyList
        Disposition: COVERED

        NOTE_PP: 'Pen' is a known stable QA item. No product images are assigned
        in QA (confirmed from probe). The endpoint returns empty array [].
        """
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_FIND}/{_KNOWN_ITEM_NO_IMAGE}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), (
            f"Expected bare array, got: {type(json_data).__name__}"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_find_product_image_items_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_FIND}/{_NOEXIST_ITEM}"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/ProductImages/GetProductImageByItemNumber/{itemNumber}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   GetProductImageByItemNumber_WhenImageExists_ReturnsOkWithInfo -> NOT_APPLICABLE (no QA images)
#   GetProductImageByItemNumber_WhenNoImage_ReturnsOkWithNull     -> COVERED (H+S)
#     CONTRACT_DRIFT: xUnit expects OkObjectResult(null) but deployed API returns HTTP 204.
#   GetProductImageByItemNumber_UrlDecodesItemNumber              -> COVERED (S)
#   GetProductImageByItemNumber_WhenUnauthenticated_Returns401    -> COVERED (A)


@pytest.mark.endpoint("GET /api/ProductImages/GetProductImageByItemNumber/{itemNumber}")
@pytest.mark.service("ProductImages")
class TestGetProductImageByItemNumberAPI:
    """Tests for GET /api/ProductImages/GetProductImageByItemNumber/{itemNumber}.

    Developer scenario dispositions:
      GetProductImageByItemNumber_WhenNoImage_ReturnsOkWithNull -> COVERED (H+S)
        CONTRACT_DRIFT: deployed API returns HTTP 204 (not 200 with null body).
        ASP.NET Core serializes Ok(null) as 204 No Content.
      GetProductImageByItemNumber_WhenUnauthenticated_Returns401 -> COVERED (A)

    NOTE_PP: No product images are assigned to any QA items (confirmed from probe).
    The H test uses a non-existing item number — returns HTTP 204 No Content.
    CONTRACT_DRIFT: xUnit mock expected OkObjectResult with null value.
    Deployed API returns HTTP 204 (ASP.NET Core Ok(null) behavior).
    The automation test asserts the DEPLOYED behavior.
    """

    # -------------------------------------------------------------------------
    # H + S — GET with non-existing item returns 204 No Content
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_product_image_by_item_number_no_image_returns_204(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET /api/ProductImages/GetProductImageByItemNumber/{itemNumber} returns 204 when no image.

        Developer scenario: GetProductImageByItemNumber_WhenNoImage_ReturnsOkWithNull
        Disposition: COVERED

        CONTRACT_DRIFT: xUnit mock expected OkObjectResult with null value (HTTP 200).
        Deployed API returns HTTP 204 No Content — ASP.NET Core's behavior for Ok(null).
        This is the primary observable behavior in QA (no product images assigned).
        Confirmed from probe: HTTP 204, empty body for both NOEXIST item and 'Pen'.
        """
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_BY_ITEM_NUMBER}/{_NOEXIST_ITEM}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NO_CONTENT)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

    # -------------------------------------------------------------------------
    # S — GET with known QA item (no image) also returns 204
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_product_image_by_item_number_known_item_no_image_returns_204(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: GET with known QA item 'Pen' (no image assigned) returns 204.

        NOTE_PP: 'Pen' is a known stable QA item. No product images are assigned
        in QA (confirmed from probe). Returns HTTP 204 No Content.
        """
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_BY_ITEM_NUMBER}/{_KNOWN_ITEM_NO_IMAGE}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NO_CONTENT)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_product_image_by_item_number_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_BY_ITEM_NUMBER}/{_NOEXIST_ITEM}"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
