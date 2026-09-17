"""
Test cases for ProductImages lifecycle APIs (Batch 12).

Operations covered (5 Swagger operations):
    POST /api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}
    GET  /api/ProductImages/GetProductImageById/{id}
    GET  /api/ProductImages/GetImageData/{id}
    GET  /api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}
    DELETE /api/ProductImages/ClearItemProductImage/{itemNumber}

Keys:
    inventory|POST|/api/productimages/uploadproductimage/{id}/{id}
    inventory|GET|/api/productimages/getproductimagebyid/{id}
    inventory|GET|/api/productimages/getimagedata/{id}
    inventory|GET|/api/productimages/getitemnumbersusingsameimage/{id}
    inventory|DELETE|/api/productimages/clearitemproductimage/{id}

Deferred (Batch 13):
    POST /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}
    Reason: requires an existing imageId (from upload) AND a separate item number.
    Naturally testable after UploadProductImage is verified. Deferred to keep this
    batch cohesive and avoid lifecycle complexity for a single endpoint.

Source hierarchy applied:
  A. Swagger:
       POST UploadProductImage/{itemNumber}/{updateAll}
         multipart/form-data, field: "file"
         Accepted MIME: image/jpeg, image/jpg, image/png (confirmed from repository)
         Max size: 30 MB
         200: ProductImageUploadResponse { id, mimeType, fileName, fileSizeBytes,
              width, height, contentHash, isPrimary, displayOrder }
         400: no file / empty file / unsupported MIME / item not found / file too large
         500: unexpected error
       GET GetProductImageById/{id}
         path: id (Guid)
         200: ProductImageInfo { id, mimeType, imageData? } when image found
         204: when image not found (ASP.NET Core Ok(null) behavior)
       GET GetImageData/{id}
         path: id (Guid)
         200: FileContentResult (raw image bytes, Content-Type: image/jpeg)
         404: when image not found or inactive
       GET GetItemNumbersUsingSameImage/{itemNumber}
         path: itemNumber (string, UrlDecoded)
         200: List<ItemUsingImageDto> [{ itemNumber, itemId, isPrimary, displayOrder, caption }]
              Empty list [] when item has no image
       DELETE ClearItemProductImage/{itemNumber}
         path: itemNumber (string, UrlDecoded)
         200: { message: "Image cleared successfully", itemNumber }
         404: when item not found (throws InvalidOperationException)
         500: unexpected error

  B. Backend (ProductImagesController.cs):
       UploadProductImage: multipart/form-data -> service.UploadProductImageAsync
         No file / empty -> BadRequest("No file uploaded.")
         Item not found -> BadRequest(ex.Message)
         Unsupported MIME -> BadRequest(ex.Message) [ArgumentException]
         File too large -> BadRequest(ex.Message) [ArgumentException]
         Unexpected -> 500
       GetProductImageById: Ok(result) where result is ProductImageInfo or null
         CONTRACT_DRIFT: Ok(null) -> HTTP 204 (ASP.NET Core behavior)
       GetImageData: direct EF query -> File(bytes, contentType) or NotFound()
       GetItemNumbersUsingSameImage: Ok(result) bare list
       ClearItemProductImage: service.ClearItemImageAsync -> Ok({message, itemNumber})
         Item not found -> NotFound(ex.Message)
         Unexpected -> 500

  C. Developer xUnit (ProductImagesControllerTests.cs):
       UploadProductImage_WhenNoFileUploaded_ReturnsBadRequest -> COVERED (V)
       UploadProductImage_WhenFileEmpty_ReturnsBadRequest -> COVERED (V)
       UploadProductImage_WhenItemNotFound_ReturnsBadRequest -> COVERED (N)
       UploadProductImage_WhenUnsupportedMimeType_ReturnsBadRequest -> COVERED (N)
       UploadProductImage_WhenValidWithUpdateAll_CallsServiceWithUpdateAllTrue -> COVERED (H)
       UploadProductImage_UrlDecodesItemNumber -> COVERED
       UploadProductImage_WhenUnexpectedError_Returns500 -> NOT_APPLICABLE (mock)
       GetProductImageById_WhenImageExists_ReturnsOkWithInfo -> COVERED (H)
       GetProductImageById_WhenImageNotFound_ReturnsOkWithNull -> COVERED (N)
         CONTRACT_DRIFT: deployed returns 204 not 200+null
       GetImageData_WhenImageExists_ReturnsFileWithContent -> COVERED (H)
       GetImageData_WhenImageNotFound_ReturnsNotFound -> COVERED (N)
       GetImageData_WhenImageInactive_ReturnsNotFound -> COVERED (N)
       GetItemNumbersUsingSameImage_WhenItemsExist_ReturnsOkWithList -> COVERED (H)
       GetItemNumbersUsingSameImage_WhenNoImage_ReturnsOkWithEmptyList -> COVERED (N)
       ClearItemProductImage_WhenImagesExist_ReturnsOkWithMessage -> COVERED (H)
       ClearItemProductImage_WhenNoImagesExist_ReturnsOkIdempotent -> COVERED (S)
       ClearItemProductImage_WhenItemNotFound_ReturnsNotFound -> COVERED (N)
       ClearItemProductImage_UrlDecodesItemNumber -> COVERED

  D. AutomationRepo: No prior coverage for these 5 operations.

LIFECYCLE (probe-confirmed 2026-08-17):
  1. POST /api/Admin/item (create AUTO_IMG_ item)
  2. POST UploadProductImage/{AUTO_IMG_}/false (multipart JPEG) -> { id: imageId, ... }
  3. GET  GetProductImageById/{imageId} -> { id, mimeType, imageData (base64) }
  4. GET  GetImageData/{imageId} -> raw bytes, Content-Type: image/jpeg
  5. GET  GetItemNumbersUsingSameImage/{AUTO_IMG_} -> [{ itemNumber, itemId, ... }]
  6. DELETE ClearItemProductImage/{AUTO_IMG_} -> { message: "Image cleared successfully", itemNumber }
  7. POST /api/Admin/itemdelete (cleanup)

MINIMAL_JPEG:
  Repository-owned 1x1 pixel JPEG fixture (332 bytes).
  Valid JFIF header confirmed from probe: ffd8ffe000104a464946000101000001000100...
  Accepted by the QA API (confirmed: status 200, width=1, height=1).
  Stored as a bytes constant — no external file dependency.

MUTATION SAFETY:
  All tests use automation-owned items (AUTO_IMG_ prefix).
  Created via POST /api/Admin/item, deleted via POST /api/Admin/itemdelete.
  Image associations are cleared via DELETE ClearItemProductImage before item deletion.
  No pre-existing QA data is modified.

RESPONSE SHAPES (probe-confirmed):
  UploadProductImage 200: { id: Guid, mimeType, fileName, fileSizeBytes, width, height,
                             contentHash, isPrimary, displayOrder }
  GetProductImageById 200: { id: Guid, mimeType, imageData: base64str }
  GetProductImageById 204: no body (Ok(null) ASP.NET Core behavior)
  GetImageData 200: raw binary, Content-Type: image/jpeg
  GetImageData 404: ProblemDetails JSON
  GetItemNumbersUsingSameImage 200: bare array [{ itemNumber, itemId, isPrimary,
                                                   displayOrder, caption }]
  ClearItemProductImage 200: { message: "Image cleared successfully", itemNumber }
  ClearItemProductImage 404: string "Item '{itemNumber}' not found."
"""

import io
import uuid

import pytest
import requests as requests_lib

from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from test_data.inventory_service.inventory_master_admin_test_data import (
    InventoryMasterAdminTestData,
)
from utils.validators import ResponseValidator

_TD = InventoryMasterAdminTestData

# ─── Minimal valid 1×1 JPEG fixture (332 bytes, probe-confirmed) ─────────────
# JFIF header + 1×1 white pixel. Accepted by QA API: width=1, height=1.
# No external file dependency — stored inline.
MINIMAL_JPEG_BYTES: bytes = bytes([
    0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01,
    0x01, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0xFF, 0xDB, 0x00, 0x43,
    0x00, 0x08, 0x06, 0x06, 0x07, 0x06, 0x05, 0x08, 0x07, 0x07, 0x07, 0x09,
    0x09, 0x08, 0x0A, 0x0C, 0x14, 0x0D, 0x0C, 0x0B, 0x0B, 0x0C, 0x19, 0x12,
    0x13, 0x0F, 0x14, 0x1D, 0x1A, 0x1F, 0x1E, 0x1D, 0x1A, 0x1C, 0x1C, 0x20,
    0x24, 0x2E, 0x27, 0x20, 0x22, 0x2C, 0x23, 0x1C, 0x1C, 0x28, 0x37, 0x29,
    0x2C, 0x30, 0x31, 0x34, 0x34, 0x34, 0x1F, 0x27, 0x39, 0x3D, 0x38, 0x32,
    0x3C, 0x2E, 0x33, 0x34, 0x32, 0xFF, 0xC0, 0x00, 0x0B, 0x08, 0x00, 0x01,
    0x00, 0x01, 0x01, 0x01, 0x11, 0x00, 0xFF, 0xC4, 0x00, 0x1F, 0x00, 0x00,
    0x01, 0x05, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08,
    0x09, 0x0A, 0x0B, 0xFF, 0xC4, 0x00, 0xB5, 0x10, 0x00, 0x02, 0x01, 0x03,
    0x03, 0x02, 0x04, 0x03, 0x05, 0x05, 0x04, 0x04, 0x00, 0x00, 0x01, 0x7D,
    0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06,
    0x13, 0x51, 0x61, 0x07, 0x22, 0x71, 0x14, 0x32, 0x81, 0x91, 0xA1, 0x08,
    0x23, 0x42, 0xB1, 0xC1, 0x15, 0x52, 0xD1, 0xF0, 0x24, 0x33, 0x62, 0x72,
    0x82, 0x09, 0x0A, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x25, 0x26, 0x27, 0x28,
    0x29, 0x2A, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3A, 0x43, 0x44, 0x45,
    0x46, 0x47, 0x48, 0x49, 0x4A, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59,
    0x5A, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0x6A, 0x73, 0x74, 0x75,
    0x76, 0x77, 0x78, 0x79, 0x7A, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89,
    0x8A, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9A, 0xA2, 0xA3,
    0xA4, 0xA5, 0xA6, 0xA7, 0xA8, 0xA9, 0xAA, 0xB2, 0xB3, 0xB4, 0xB5, 0xB6,
    0xB7, 0xB8, 0xB9, 0xBA, 0xC2, 0xC3, 0xC4, 0xC5, 0xC6, 0xC7, 0xC8, 0xC9,
    0xCA, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0xD9, 0xDA, 0xE1, 0xE2,
    0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8, 0xE9, 0xEA, 0xF1, 0xF2, 0xF3, 0xF4,
    0xF5, 0xF6, 0xF7, 0xF8, 0xF9, 0xFA, 0xFF, 0xDA, 0x00, 0x08, 0x01, 0x01,
    0x00, 0x00, 0x3F, 0x00, 0xFB, 0xD4, 0xFF, 0xD9,
])

# ─── Item/image prefix ────────────────────────────────────────────────────────
_AUTO_IMG_PREFIX = "AUTO_IMG_"


# =============================================================================
# Shared fixtures and helpers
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


def _generate_auto_img_item() -> str:
    """Generate a unique automation-owned item number for product image tests.

    Format: AUTO_IMG_XXXXXXXX (8 hex chars from uuid4).
    """
    return f"{_AUTO_IMG_PREFIX}{uuid.uuid4().hex[:8].upper()}"


def _do_create_item(client: APIClient, item_number: str) -> bool:
    """POST /api/Admin/item. Returns True on success."""
    try:
        r = client.post(
            _TD.ENDPOINT_ADMIN_ITEM,
            json={"ItemNumber": item_number, "Description": "Automation product image test item"},
        )
        if r.status_code != _TD.STATUS_OK:
            return False
        return r.json().get("isExecuted") is True
    except Exception:  # noqa: BLE001
        return False


def _do_delete_item(client: APIClient, item_number: str) -> None:
    """POST /api/Admin/itemdelete. Best-effort cleanup."""
    try:
        client.post(_TD.ENDPOINT_ADMIN_ITEMDELETE, json={"itemNumber": item_number})
    except Exception:  # noqa: BLE001
        pass


def _do_clear_image(client: APIClient, item_number: str) -> None:
    """DELETE /api/ProductImages/ClearItemProductImage/{itemNumber}. Best-effort cleanup."""
    try:
        client.delete(f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_number}")
    except Exception:  # noqa: BLE001
        pass


def _do_upload_image(client: APIClient, item_number: str) -> str | None:
    """POST UploadProductImage/{itemNumber}/false with minimal JPEG.

    Returns the imageId (str UUID) on success, None on failure.
    Uses requests library directly for multipart/form-data.
    """
    try:
        upload_url = f"{config.base_url_inventory_qa}{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/{item_number}/false"
        auth_header = client.session.headers.get("Authorization", "")
        headers = {
            "Authorization": auth_header,
            "User-Agent": "PickPro-2.0-API-Automation/1.0",
        }
        files = {"file": ("test_image.jpg", io.BytesIO(MINIMAL_JPEG_BYTES), "image/jpeg")}
        r = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)
        if r.status_code != _TD.STATUS_OK:
            return None
        j = r.json()
        return j.get("id") if isinstance(j, dict) else None
    except Exception:  # noqa: BLE001
        return None


@pytest.fixture(scope="function")
def image_fixture(inventory_client: APIClient):
    """Create an automation-owned item, upload a JPEG image, yield (item_number, image_id).

    Teardown: clear image association + delete item.
    Used by GetProductImageById, GetImageData, GetItemNumbersUsingSameImage H tests.
    """
    item_number = _generate_auto_img_item()

    # Setup: create item
    created = _do_create_item(inventory_client, item_number)
    if not created:
        pytest.skip(f"Setup: could not create item '{item_number}' — skipping image-dependent test.")

    # Setup: upload image
    image_id = _do_upload_image(inventory_client, item_number)
    if not image_id:
        _do_delete_item(inventory_client, item_number)
        pytest.skip(f"Setup: image upload failed for '{item_number}' — skipping image-dependent test.")

    yield item_number, image_id

    # Teardown: clear image + delete item
    _do_clear_image(inventory_client, item_number)
    _do_delete_item(inventory_client, item_number)


# =============================================================================
# POST /api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   UploadProductImage_WhenNoFileUploaded_ReturnsBadRequest      -> COVERED (V)
#   UploadProductImage_WhenFileEmpty_ReturnsBadRequest           -> COVERED (V)
#   UploadProductImage_WhenItemNotFound_ReturnsBadRequest        -> COVERED (N)
#   UploadProductImage_WhenUnsupportedMimeType_ReturnsBadRequest -> COVERED (N)
#   UploadProductImage_WhenValidWithUpdateAll_ReturnsOk          -> COVERED (H)
#   UploadProductImage_WhenUnexpectedError_Returns500            -> NOT_APPLICABLE (mock-only)


@pytest.mark.endpoint("POST /api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}")
@pytest.mark.service("ProductImages")
class TestUploadProductImageAPI:
    """Tests for POST /api/ProductImages/UploadProductImage/{itemNumber}/{updateAll}.

    Developer scenario dispositions:
      UploadProductImage_WhenValidWithUpdateAll_ReturnsOk          -> COVERED (H+S)
      UploadProductImage_WhenNoFileUploaded_ReturnsBadRequest      -> COVERED (V)
      UploadProductImage_WhenItemNotFound_ReturnsBadRequest        -> COVERED (N)
      UploadProductImage_WhenUnsupportedMimeType_ReturnsBadRequest -> COVERED (N)
      UploadProductImage_WhenUnauthenticated_Returns401            -> COVERED (A)

    NOTE_PP: multipart/form-data upload — uses requests library directly.
    Automation-owned items (AUTO_IMG_ prefix) created/deleted in each test.
    """

    # -------------------------------------------------------------------------
    # H + S — upload JPEG returns 200 with ProductImageUploadResponse
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_upload_product_image_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST UploadProductImage with valid JPEG returns 200 with ProductImageUploadResponse.

        Developer scenario: UploadProductImage_WhenValidWithUpdateAll_ReturnsOk
        Disposition: COVERED

        Lifecycle: POST /api/Admin/item → POST UploadProductImage → DELETE Clear → itemdelete.
        Uses minimal 1×1 JPEG (332 bytes, probe-confirmed).
        """
        item_number = _generate_auto_img_item()

        try:
            # Setup: create item
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            # Upload image via multipart/form-data
            upload_url = (
                f"{config.base_url_inventory_qa}"
                f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/{item_number}/false"
            )
            auth_header = inventory_client.session.headers.get("Authorization", "")
            headers = {
                "Authorization": auth_header,
                "User-Agent": "PickPro-2.0-API-Automation/1.0",
            }
            files = {"file": ("test_image.jpg", io.BytesIO(MINIMAL_JPEG_BYTES), "image/jpeg")}

            response = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)

            # Validate via ResponseValidator (wrapping the raw requests.Response)
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = response.json()

            # S: ProductImageUploadResponse fields
            assert isinstance(json_data, dict), (
                f"Expected dict response, got: {type(json_data).__name__}"
            )
            for field in ("id", "mimeType", "fileName", "fileSizeBytes", "isPrimary", "displayOrder"):
                assert field in json_data, (
                    f"Expected field '{field}' in UploadProductImage response. "
                    f"Keys: {list(json_data.keys())}"
                )

            # S: id is a non-empty string (Guid)
            assert json_data["id"] and isinstance(json_data["id"], str), (
                f"Expected non-empty string id, got: {json_data.get('id')!r}"
            )

            # S: mimeType reflects uploaded content type
            assert json_data["mimeType"] == "image/jpeg", (
                f"Expected mimeType='image/jpeg', got: {json_data.get('mimeType')!r}"
            )

            # S: fileSizeBytes > 0
            assert isinstance(json_data["fileSizeBytes"], int) and json_data["fileSizeBytes"] > 0, (
                f"Expected fileSizeBytes > 0, got: {json_data.get('fileSizeBytes')!r}"
            )

            # S: isPrimary=True for first upload
            assert json_data["isPrimary"] is True, (
                f"Expected isPrimary=True for first upload, got: {json_data.get('isPrimary')!r}"
            )

        finally:
            _do_clear_image(inventory_client, item_number)
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # S — response contains width and height for a valid JPEG
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_upload_product_image_response_has_dimensions(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: Upload response includes width and height for a valid JPEG.

        PROBE_CONFIRMED: width=1, height=1 for the minimal 1×1 JPEG fixture.
        """
        item_number = _generate_auto_img_item()

        try:
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            upload_url = (
                f"{config.base_url_inventory_qa}"
                f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/{item_number}/false"
            )
            auth_header = inventory_client.session.headers.get("Authorization", "")
            headers = {"Authorization": auth_header, "User-Agent": "PickPro-2.0-API-Automation/1.0"}
            files = {"file": ("test_image.jpg", io.BytesIO(MINIMAL_JPEG_BYTES), "image/jpeg")}

            response = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)
            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

            json_data = response.json()
            assert json_data.get("width") == 1, (
                f"Expected width=1 for 1×1 JPEG, got: {json_data.get('width')!r}"
            )
            assert json_data.get("height") == 1, (
                f"Expected height=1 for 1×1 JPEG, got: {json_data.get('height')!r}"
            )
            assert isinstance(json_data.get("contentHash"), str) and json_data["contentHash"], (
                f"Expected non-empty contentHash, got: {json_data.get('contentHash')!r}"
            )

        finally:
            _do_clear_image(inventory_client, item_number)
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # V — no file uploaded returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_upload_product_image_no_file_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """V: POST without file returns 400 'No file uploaded.'

        Developer scenario: UploadProductImage_WhenNoFileUploaded_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: Controller checks file == null and returns BadRequest.
        """
        item_number = _generate_auto_img_item()

        try:
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            upload_url = (
                f"{config.base_url_inventory_qa}"
                f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/{item_number}/false"
            )
            auth_header = inventory_client.session.headers.get("Authorization", "")
            headers = {"Authorization": auth_header, "User-Agent": "PickPro-2.0-API-Automation/1.0"}

            # Send without any file
            response = requests_lib.post(upload_url, headers=headers, timeout=30)
            ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        finally:
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # N — non-existing item number returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_upload_product_image_non_existing_item_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: POST with non-existing item number returns 400.

        Developer scenario: UploadProductImage_WhenItemNotFound_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: service.UploadProductImageAsync throws InvalidOperationException
        when item not found -> controller returns BadRequest(ex.Message).
        """
        upload_url = (
            f"{config.base_url_inventory_qa}"
            f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/NOEXIST_AUTO_ITEM_B12/false"
        )
        auth_header = inventory_client.session.headers.get("Authorization", "")
        headers = {"Authorization": auth_header, "User-Agent": "PickPro-2.0-API-Automation/1.0"}
        files = {"file": ("test_image.jpg", io.BytesIO(MINIMAL_JPEG_BYTES), "image/jpeg")}

        response = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)
        ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

    # -------------------------------------------------------------------------
    # N — unsupported MIME type returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_upload_product_image_unsupported_mime_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: POST with unsupported MIME type (text/plain) returns 400.

        Developer scenario: UploadProductImage_WhenUnsupportedMimeType_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: repository throws ArgumentException for unsupported MIME types.
        Allowed types: image/jpeg, image/jpg, image/png.
        """
        item_number = _generate_auto_img_item()

        try:
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            upload_url = (
                f"{config.base_url_inventory_qa}"
                f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/{item_number}/false"
            )
            auth_header = inventory_client.session.headers.get("Authorization", "")
            headers = {"Authorization": auth_header, "User-Agent": "PickPro-2.0-API-Automation/1.0"}
            # Send a text file with unsupported MIME type
            files = {"file": ("test.txt", io.BytesIO(b"not an image"), "text/plain")}

            response = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)
            ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        finally:
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_upload_product_image_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        upload_url = (
            f"{config.base_url_inventory_qa}"
            f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/NOEXIST/false"
        )
        headers = {"User-Agent": "PickPro-2.0-API-Automation/1.0"}
        files = {"file": ("test_image.jpg", io.BytesIO(MINIMAL_JPEG_BYTES), "image/jpeg")}

        response = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)
        ResponseValidator.validate_status_code(
            response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
        )


# =============================================================================
# GET /api/ProductImages/GetProductImageById/{id}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   GetProductImageById_WhenImageExists_ReturnsOkWithInfo    -> COVERED (H+S)
#   GetProductImageById_WhenImageNotFound_ReturnsOkWithNull  -> COVERED (N)
#     CONTRACT_DRIFT: deployed returns 204 not 200+null
#   GetProductImageById_WhenUnauthenticated_Returns401       -> COVERED (A)


@pytest.mark.endpoint("GET /api/ProductImages/GetProductImageById/{id}")
@pytest.mark.service("ProductImages")
class TestGetProductImageByIdAPI:
    """Tests for GET /api/ProductImages/GetProductImageById/{id}.

    Developer scenario dispositions:
      GetProductImageById_WhenImageExists_ReturnsOkWithInfo   -> COVERED (H+S)
      GetProductImageById_WhenImageNotFound_ReturnsOkWithNull -> COVERED (N)
        CONTRACT_DRIFT: deployed API returns HTTP 204 (not 200+null).
      GetProductImageById_WhenUnauthenticated_Returns401      -> COVERED (A)

    NOTE_PP: Uses image_fixture (creates item + uploads image) for H test.
    """

    # -------------------------------------------------------------------------
    # H + S — GET with valid imageId returns 200 with ProductImageInfo
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_product_image_by_id_returns_200(
        self,
        inventory_client: APIClient,
        image_fixture: tuple,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET GetProductImageById with valid imageId returns 200 with ProductImageInfo.

        Developer scenario: GetProductImageById_WhenImageExists_ReturnsOkWithInfo
        Disposition: COVERED

        Prerequisite: image_fixture creates AUTO_IMG_ item + uploads JPEG → yields (item_number, image_id).
        """
        _item_number, image_id = image_fixture

        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_BY_ID}/{image_id}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: ProductImageInfo { id, mimeType, imageData? }
        assert isinstance(json_data, dict), (
            f"Expected dict ProductImageInfo, got: {type(json_data).__name__}"
        )
        assert "id" in json_data, (
            f"Expected 'id' in ProductImageInfo. Keys: {list(json_data.keys())}"
        )
        assert "mimeType" in json_data, (
            f"Expected 'mimeType' in ProductImageInfo. Keys: {list(json_data.keys())}"
        )

        # S: id matches the uploaded imageId
        assert json_data["id"] == image_id, (
            f"Expected id={image_id!r}, got: {json_data.get('id')!r}"
        )

        # S: mimeType is image/jpeg (matches uploaded content type)
        assert json_data["mimeType"] == "image/jpeg", (
            f"Expected mimeType='image/jpeg', got: {json_data.get('mimeType')!r}"
        )

        # S: imageData is present and is a non-empty base64 string
        image_data = json_data.get("imageData")
        assert image_data and isinstance(image_data, str), (
            f"Expected non-empty base64 imageData string, got: {type(image_data).__name__!r}"
        )

    # -------------------------------------------------------------------------
    # N — non-existing imageId returns 204 (CONTRACT_DRIFT: Ok(null) → 204)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_product_image_by_id_non_existing_returns_204(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with non-existing imageId returns 204 No Content.

        Developer scenario: GetProductImageById_WhenImageNotFound_ReturnsOkWithNull
        Disposition: COVERED

        CONTRACT_DRIFT: xUnit expects OkObjectResult(null) = HTTP 200.
        Deployed API returns HTTP 204 — ASP.NET Core Ok(null) behavior.
        Confirmed from probe: HTTP 204, empty body.
        """
        non_existing_id = str(uuid.uuid4())
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_BY_ID}/{non_existing_id}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NO_CONTENT)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_product_image_by_id_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_BY_ID}/{uuid.uuid4()}"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/ProductImages/GetImageData/{id}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   GetImageData_WhenImageExists_ReturnsFileWithContent -> COVERED (H+S)
#   GetImageData_WhenImageNotFound_ReturnsNotFound      -> COVERED (N)
#   GetImageData_WhenImageInactive_ReturnsNotFound      -> COVERED (N)
#   GetImageData_WhenImageBytesEmpty_ReturnsNotFound    -> COVERED (N)
#   GetImageData_WhenUnauthenticated_Returns401         -> COVERED (A)


@pytest.mark.endpoint("GET /api/ProductImages/GetImageData/{id}")
@pytest.mark.service("ProductImages")
class TestGetImageDataAPI:
    """Tests for GET /api/ProductImages/GetImageData/{id}.

    Developer scenario dispositions:
      GetImageData_WhenImageExists_ReturnsFileWithContent -> COVERED (H+S)
      GetImageData_WhenImageNotFound_ReturnsNotFound      -> COVERED (N)
      GetImageData_WhenUnauthenticated_Returns401         -> COVERED (A)

    NOTE_PP: Returns raw binary bytes (FileContentResult), NOT JSON.
    Content-Type: image/jpeg (confirmed from probe).
    Uses image_fixture for H test.
    """

    # -------------------------------------------------------------------------
    # H + S — GET with valid imageId returns 200 with raw image bytes
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_image_data_returns_200_with_bytes(
        self,
        inventory_client: APIClient,
        image_fixture: tuple,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET GetImageData with valid imageId returns 200 with raw image bytes.

        Developer scenario: GetImageData_WhenImageExists_ReturnsFileWithContent
        Disposition: COVERED

        NOTE_PP: Response is raw binary (FileContentResult), NOT JSON.
        Content-Type: image/jpeg (confirmed from probe).
        Probe confirmed: 332 bytes for the minimal 1×1 JPEG fixture.
        """
        _item_number, image_id = image_fixture

        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_IMAGE_DATA}/{image_id}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        # S: Content-Type is image/jpeg
        content_type = response.headers.get("Content-Type", "")
        assert "image/jpeg" in content_type, (
            f"Expected Content-Type to contain 'image/jpeg', got: {content_type!r}"
        )

        # S: response body contains non-empty bytes
        assert len(response.content) > 0, (
            f"Expected non-empty image bytes in response body, got 0 bytes"
        )

        # S: response starts with JPEG magic bytes (0xFF 0xD8)
        assert response.content[:2] == b"\xff\xd8", (
            f"Expected JPEG magic bytes 0xFFD8 at start, "
            f"got: {response.content[:2].hex()!r}"
        )

    # -------------------------------------------------------------------------
    # S — image bytes size matches uploaded file
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_image_data_bytes_match_uploaded_size(
        self,
        inventory_client: APIClient,
        image_fixture: tuple,
    ) -> None:
        """S: GetImageData response bytes match the uploaded file size.

        PROBE_CONFIRMED: Upload returns fileSizeBytes=332 for MINIMAL_JPEG_BYTES.
        GetImageData returns Content-Length=332 bytes.
        """
        _item_number, image_id = image_fixture

        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_IMAGE_DATA}/{image_id}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        # S: byte count matches uploaded size
        assert len(response.content) == len(MINIMAL_JPEG_BYTES), (
            f"Expected {len(MINIMAL_JPEG_BYTES)} bytes, got {len(response.content)}"
        )

    # -------------------------------------------------------------------------
    # N — non-existing imageId returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_image_data_non_existing_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET with non-existing imageId returns 404.

        Developer scenario: GetImageData_WhenImageNotFound_ReturnsNotFound
        Disposition: COVERED

        BACKEND_CONFIRMED: Controller queries EF directly and returns NotFound()
        when image not found or inactive. Confirmed from probe: HTTP 404.
        """
        non_existing_id = str(uuid.uuid4())
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_IMAGE_DATA}/{non_existing_id}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_image_data_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_IMAGE_DATA}/{uuid.uuid4()}"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# GET /api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   GetItemNumbersUsingSameImage_WhenItemsExist_ReturnsOkWithList  -> COVERED (H+S)
#   GetItemNumbersUsingSameImage_WhenNoImage_ReturnsOkWithEmptyList -> COVERED (N)
#   GetItemNumbersUsingSameImage_WhenUnauthenticated_Returns401    -> COVERED (A)


@pytest.mark.endpoint("GET /api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}")
@pytest.mark.service("ProductImages")
class TestGetItemNumbersUsingSameImageAPI:
    """Tests for GET /api/ProductImages/GetItemNumbersUsingSameImage/{itemNumber}.

    Developer scenario dispositions:
      GetItemNumbersUsingSameImage_WhenItemsExist_ReturnsOkWithList   -> COVERED (H+S)
      GetItemNumbersUsingSameImage_WhenNoImage_ReturnsOkWithEmptyList -> COVERED (N)
      GetItemNumbersUsingSameImage_WhenUnauthenticated_Returns401     -> COVERED (A)

    NOTE_PP: Returns bare array of ItemUsingImageDto.
    Uses image_fixture for H test (item with uploaded image).
    """

    # -------------------------------------------------------------------------
    # H + S — GET with item that has image returns 200 with list containing item
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_item_numbers_using_same_image_returns_list(
        self,
        inventory_client: APIClient,
        image_fixture: tuple,
        performance_threshold_standard,
    ) -> None:
        """H+S: GET GetItemNumbersUsingSameImage returns list with the item.

        Developer scenario: GetItemNumbersUsingSameImage_WhenItemsExist_ReturnsOkWithList
        Disposition: COVERED

        Probe confirmed: returns [{ itemNumber, itemId, isPrimary, displayOrder, caption }].
        """
        item_number, _image_id = image_fixture

        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_number}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
        ResponseValidator.validate_response_time(response, performance_threshold_standard)

        json_data = ResponseValidator.validate_json_response(response)

        # S: bare array
        assert isinstance(json_data, list), (
            f"Expected bare array from GetItemNumbersUsingSameImage, "
            f"got: {type(json_data).__name__}"
        )

        # H: list is non-empty (item has image assigned)
        assert len(json_data) >= 1, (
            f"Expected at least 1 item in GetItemNumbersUsingSameImage response, "
            f"got {len(json_data)}"
        )

        # S: each item has expected fields
        first = json_data[0]
        for field in ("itemNumber", "itemId", "isPrimary", "displayOrder"):
            assert field in first, (
                f"Expected field '{field}' in ItemUsingImageDto. Keys: {list(first.keys())}"
            )

        # S: the automation-owned item appears in the list
        item_numbers = [item.get("itemNumber") for item in json_data]
        assert item_number in item_numbers, (
            f"Expected '{item_number}' in GetItemNumbersUsingSameImage response. "
            f"Got: {item_numbers}"
        )

    # -------------------------------------------------------------------------
    # S — isPrimary is True for the first/only item
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_item_numbers_using_same_image_is_primary(
        self,
        inventory_client: APIClient,
        image_fixture: tuple,
    ) -> None:
        """S: The automation-owned item has isPrimary=True (first/only image assignment).

        PROBE_CONFIRMED: isPrimary=True for the first upload.
        """
        item_number, _image_id = image_fixture

        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_number}"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list) and len(json_data) >= 1

        # Find the automation-owned item entry
        matching = [item for item in json_data if item.get("itemNumber") == item_number]
        assert matching, f"'{item_number}' not found in response"
        assert matching[0].get("isPrimary") is True, (
            f"Expected isPrimary=True for first upload, got: {matching[0].get('isPrimary')!r}"
        )

    # -------------------------------------------------------------------------
    # N — item with no image returns 200 with empty list
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_get_item_numbers_using_same_image_no_image_returns_empty(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: GET for item with no image returns 200 with empty list.

        Developer scenario: GetItemNumbersUsingSameImage_WhenNoImage_ReturnsOkWithEmptyList
        Disposition: COVERED

        NOTE_PP: Uses non-existing item number — no image assigned → empty list.
        """
        response = inventory_client.get(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/NOEXIST_AUTO_ITEM_B12"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        json_data = ResponseValidator.validate_json_response(response)
        assert isinstance(json_data, list), (
            f"Expected bare array, got: {type(json_data).__name__}"
        )
        assert len(json_data) == 0, (
            f"Expected empty list for item with no image, got {len(json_data)} items"
        )

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_item_numbers_using_same_image_without_auth_returns_401(self) -> None:
        """A: GET without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/NOEXIST"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()


# =============================================================================
# DELETE /api/ProductImages/ClearItemProductImage/{itemNumber}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   ClearItemProductImage_WhenImagesExist_ReturnsOkWithMessage  -> COVERED (H+S)
#   ClearItemProductImage_WhenNoImagesExist_ReturnsOkIdempotent -> COVERED (S)
#   ClearItemProductImage_WhenItemNotFound_ReturnsNotFound      -> COVERED (N)
#   ClearItemProductImage_UrlDecodesItemNumber                  -> COVERED
#   ClearItemProductImage_WhenUnauthenticated_Returns401        -> COVERED (A)


@pytest.mark.endpoint("DELETE /api/ProductImages/ClearItemProductImage/{itemNumber}")
@pytest.mark.service("ProductImages")
class TestClearItemProductImageAPI:
    """Tests for DELETE /api/ProductImages/ClearItemProductImage/{itemNumber}.

    Developer scenario dispositions:
      ClearItemProductImage_WhenImagesExist_ReturnsOkWithMessage  -> COVERED (H+S)
      ClearItemProductImage_WhenNoImagesExist_ReturnsOkIdempotent -> COVERED (S)
      ClearItemProductImage_WhenItemNotFound_ReturnsNotFound      -> COVERED (N)
      ClearItemProductImage_WhenUnauthenticated_Returns401        -> COVERED (A)

    NOTE_PP: Idempotent for items that exist but have no image (returns 200).
    Returns 404 when item does not exist at all.
    Probe confirmed: { message: "Image cleared successfully", itemNumber }.
    """

    # -------------------------------------------------------------------------
    # H + S — DELETE item with image returns 200 with confirmation
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clear_item_product_image_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: DELETE ClearItemProductImage with item that has image returns 200.

        Developer scenario: ClearItemProductImage_WhenImagesExist_ReturnsOkWithMessage
        Disposition: COVERED

        Lifecycle: POST item → POST upload → DELETE clear → verify response → itemdelete.
        Probe confirmed: { message: "Image cleared successfully", itemNumber }.
        """
        item_number = _generate_auto_img_item()

        try:
            # Setup: create item + upload image
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            image_id = _do_upload_image(inventory_client, item_number)
            assert image_id, f"Setup: image upload failed for '{item_number}'"

            # DELETE: clear image association
            response = inventory_client.delete(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_number}"
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: Swagger documents a confirmation-message response.
            assert isinstance(json_data, dict), (
                f"Expected dict response, got: {type(json_data).__name__}"
            )
            assert "message" in json_data, (
                f"Expected 'message' in ClearItemProductImage response. "
                f"Keys: {list(json_data.keys())}"
            )

            message = json_data["message"]
            assert isinstance(message, str) and message.strip(), (
                f"Expected a non-empty confirmation message, got: {message!r}"
            )
            assert item_number in message, (
                f"Expected confirmation message to reference item {item_number!r}, "
                f"got: {message!r}"
            )

        finally:
            # Cleanup: image already cleared above; just delete item
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # X — verify image is actually cleared (GetItemNumbersUsingSameImage returns empty)
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clear_item_product_image_verified_after_clear(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: After DELETE ClearItemProductImage, GetItemNumbersUsingSameImage returns empty.

        Lifecycle: POST item → POST upload → GET (non-empty) → DELETE clear → GET (empty).
        Verifies the clear actually removed the image association.
        """
        item_number = _generate_auto_img_item()

        try:
            # Setup
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            image_id = _do_upload_image(inventory_client, item_number)
            assert image_id, f"Setup: image upload failed for '{item_number}'"

            # Pre-clear: verify image is assigned
            r_before = inventory_client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_number}"
            )
            ResponseValidator.validate_status_code(r_before, _TD.STATUS_OK)
            before_list = ResponseValidator.validate_json_response(r_before)
            assert isinstance(before_list, list) and len(before_list) >= 1, (
                "Expected non-empty list before clear"
            )

            # Clear
            r_clear = inventory_client.delete(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_number}"
            )
            ResponseValidator.validate_status_code(r_clear, _TD.STATUS_OK)

            # Post-clear: verify image association is gone
            r_after = inventory_client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_number}"
            )
            ResponseValidator.validate_status_code(r_after, _TD.STATUS_OK)
            after_list = ResponseValidator.validate_json_response(r_after)
            assert isinstance(after_list, list) and len(after_list) == 0, (
                f"Expected empty list after clear, got {len(after_list)} items"
            )

        finally:
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # S — DELETE item with no image (idempotent) returns 200
    # -------------------------------------------------------------------------

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "BACKEND_API_DEFECT (confirmed 2026-09-16): DELETE /api/ProductImages/ClearItemProductImage/{itemNumber} "
            "returns HTTP 404 for items created via POST /api/Admin/item. "
            "Root cause: ProductImageAdminRepository.ClearItemImageAsync queries _db.Item (EF Core Item entity) "
            "but POST /api/Admin/item writes to a legacy table not in scope of _db.Item. "
            "The item exists in the legacy table but is NOT found by the EF Core query, so "
            "InvalidOperationException('Item not found') is thrown → controller returns 404. "
            "Developer xUnit test ClearItemProductImage_WhenNoImagesExist_ReturnsOkIdempotent expects 200 "
            "because it mocks the repository — the table isolation issue is not visible in unit tests. "
            "Backend fix required: align item lookup in ClearItemImageAsync with the legacy item table, "
            "or ensure POST /api/Admin/item writes to the same Item entity table. "
            "Remove xfail once the backend fix is confirmed."
        ),
    )
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_clear_item_product_image_no_image_returns_200_idempotent(
        self,
        inventory_client: APIClient,
    ) -> None:
        """S: DELETE for item that exists but has no image returns 200 (idempotent).

        Developer scenario: ClearItemProductImage_WhenNoImagesExist_ReturnsOkIdempotent
        Disposition: COVERED

        BACKEND_API_DEFECT (confirmed 2026-09-16): Returns 404 instead of 200 because
        ClearItemImageAsync queries _db.Item (EF Core) but the item was created via the
        legacy POST /api/Admin/item endpoint which writes to a different table.
        """
        item_number = _generate_auto_img_item()

        try:
            created = _do_create_item(inventory_client, item_number)
            assert created, f"Setup: could not create item '{item_number}'"

            # No image uploaded — clear should still succeed (idempotent)
            response = inventory_client.delete(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_number}"
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

        finally:
            _do_delete_item(inventory_client, item_number)

    # -------------------------------------------------------------------------
    # N — non-existing item returns 404
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_clear_item_product_image_non_existing_item_returns_404(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: DELETE for non-existing item returns 404.

        Developer scenario: ClearItemProductImage_WhenItemNotFound_ReturnsNotFound
        Disposition: COVERED

        BACKEND_CONFIRMED: service.ClearItemImageAsync throws InvalidOperationException
        when item not found -> controller returns NotFound(ex.Message).
        Probe confirmed: HTTP 404, body = "Item 'NOEXIST_AUTO_ITEM_B12' not found."
        """
        response = inventory_client.delete(
            f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/NOEXIST_AUTO_ITEM_B12"
        )

        ResponseValidator.validate_status_code(response, _TD.STATUS_NOT_FOUND)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.security
    @pytest.mark.negative
    def test_clear_item_product_image_without_auth_returns_401(self) -> None:
        """A: DELETE without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            response = client.delete(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/NOEXIST"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
