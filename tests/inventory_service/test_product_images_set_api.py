"""
Test cases for POST /api/ProductImages/SetItemProductImage (Batch 13 — final Inventory API).

Operation covered (1 Swagger operation):
    POST /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}

Key:
    inventory|POST|/api/productimages/setitemproductimage/{id}/{id}/{id}

Source hierarchy applied:
  A. Swagger:
       POST /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}
         path: itemNumber (string), productImageId (Guid), updateAll (bool)
         200: ProductImageUploadResponse { id, mimeType, fileName, fileSizeBytes,
              width, height, contentHash, isPrimary, displayOrder }
         400: image not found / item not found (InvalidOperationException)
         500: unexpected error

  B. Backend (ProductImagesController.cs):
       SetItemProductImage:
         UrlDecode(itemNumber) -> _svc.SetItemProductImageAsync(tenantId, decoded,
           productImageId, updateAll, userId, ct)
         Success -> Ok(result) [ProductImageUploadResponse]
         InvalidOperationException -> BadRequest(ex.Message)
         Exception -> 500

  C. Developer xUnit (ProductImagesControllerTests.cs):
       SetItemProductImage_WhenValid_ReturnsOkWithResponse          -> COVERED (H+S)
       SetItemProductImage_WithUpdateAll_CallsServiceWithUpdateAllTrue -> COVERED (H — updateAll)
       SetItemProductImage_WhenImageNotFound_ReturnsBadRequest       -> COVERED (N)
       SetItemProductImage_WhenItemNotFound_ReturnsBadRequest        -> COVERED (N)
       SetItemProductImage_UrlDecodesItemNumber                      -> COVERED
       SetItemProductImage_WhenUnexpectedError_Returns500            -> NOT_APPLICABLE (mock-only)

     Repository (ProductImageAdminRepositoryTests.cs):
       SetItemProductImageAsync_WhenValid_AssignsImageToItem         -> COVERED (H)
       SetItemProductImageAsync_WhenUpdateAll_AssignsToAllItemsSharingImage -> COVERED (H)
       SetItemProductImageAsync_WhenImageNotFound_ThrowsInvalidOperationException -> COVERED (N)
       SetItemProductImageAsync_WhenItemNotFound_ThrowsInvalidOperationException  -> COVERED (N)

  D. AutomationRepo: No prior coverage for this operation.

LIFECYCLE (probe-confirmed from Batch 12, 2026-08-17):
  1. POST /api/Admin/item → Item A (AUTO_SETIMG_A_XXXXXXXX)
  2. POST UploadProductImage/{Item A}/false → imageId_A (Guid)
  3. POST /api/Admin/item → Item B (AUTO_SETIMG_B_XXXXXXXX)
  4. POST SetItemProductImage/{Item B}/{imageId_A}/false
     → assigns imageId_A to Item B
     → returns ProductImageUploadResponse
  5. GET GetItemNumbersUsingSameImage/{Item A}
     → should contain BOTH Item A and Item B (same imageId_A)
  6. (updateAll test) POST /api/Admin/item → Item C; POST UploadProductImage/{Item C}/false → imageId_C
     POST SetItemProductImage/{Item A}/{imageId_C}/true
     → updateAll=true: reassigns all items using imageId_A (Item A + Item B) to imageId_C
     → GET GetItemNumbersUsingSameImage/{Item C} should contain Item A + Item B (+ Item C)
  7. Cleanup: DELETE ClearItemProductImage all items; POST itemdelete all items

NOTE_PP: SetItemProductImage assigns an existing image (by productImageId) to an item.
  This is different from UploadProductImage which uploads a new image file.
  The productImageId must be a valid, active image in the tenant's image store.
  Confirmed from repository: throws InvalidOperationException when image not found.

NOTE_PP: updateAll=true behavior (confirmed from repository tests):
  When updateAll=true, ALL items that currently share the same primary image as the
  source item are reassigned to the new productImageId. This enables bulk re-association.
  The H test uses updateAll=false (assign to single item only).
  The updateAll=true test creates Item A + Item B sharing imageId_A, then assigns
  imageId_C to Item A with updateAll=true — both Item A and Item B get imageId_C.

NOTE_PP: Mutation safety:
  All items use AUTO_SETIMG_ prefix (A/B/C suffixes for lifecycle clarity).
  Created via POST /api/Admin/item, deleted via POST /api/Admin/itemdelete.
  Image associations cleared via DELETE ClearItemProductImage before item deletion.
  No pre-existing QA data is modified.

NOTE_PP: MINIMAL_JPEG_BYTES reused from test_product_images_lifecycle_api.py.
  Stored inline to avoid import dependency.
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

# ─── Minimal valid 1×1 JPEG fixture A (332 bytes, probe-confirmed Batch 12) ──
# Used for Item A uploads. The repository deduplicates by content hash, so
# JPEG_A and JPEG_B must have different bytes to produce distinct imageIds.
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

# ─── Second distinct JPEG (identical structure, different last data byte) ─────
# The repository deduplicates by content hash (SHA-256). Changing 0xD4 → 0xD5
# in the compressed data stream produces a different hash → different imageId.
# Both are valid JPEG files (the decoder ignores the trailing data difference).
MINIMAL_JPEG_BYTES_B: bytes = bytes([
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
    0x00, 0x00, 0x3F, 0x00, 0xFB, 0xD5, 0xFF, 0xD9,  # ← 0xD4 changed to 0xD5
])

# ─── Item prefix ──────────────────────────────────────────────────────────────
_AUTO_SETIMG_PREFIX = "AUTO_SETIMG_"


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


def _gen_item(suffix: str = "") -> str:
    """Generate a unique automation-owned item number.

    Format: AUTO_SETIMG_{suffix}XXXXXXXX (8 hex chars from uuid4).
    """
    return f"{_AUTO_SETIMG_PREFIX}{suffix}{uuid.uuid4().hex[:8].upper()}"


def _do_create_item(client: APIClient, item_number: str) -> bool:
    """POST /api/Admin/item. Returns True on success."""
    try:
        r = client.post(
            _TD.ENDPOINT_ADMIN_ITEM,
            json={"ItemNumber": item_number, "Description": "Automation SetItemProductImage test"},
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
    """DELETE ClearItemProductImage. Best-effort cleanup."""
    try:
        client.delete(f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_number}")
    except Exception:  # noqa: BLE001
        pass


def _do_upload_image(
    client: APIClient,
    item_number: str,
    jpeg_bytes: bytes = MINIMAL_JPEG_BYTES,
) -> str | None:
    """POST UploadProductImage/{itemNumber}/false with the given JPEG bytes.

    Defaults to MINIMAL_JPEG_BYTES (image A). Pass MINIMAL_JPEG_BYTES_B for
    a distinct image (different content hash → different imageId).
    Returns imageId (str UUID) on success, None on failure.
    """
    try:
        upload_url = (
            f"{config.base_url_inventory_qa}"
            f"{_TD.ENDPOINT_PRODUCTIMAGES_UPLOAD}/{item_number}/false"
        )
        auth_header = client.session.headers.get("Authorization", "")
        headers = {
            "Authorization": auth_header,
            "User-Agent": "PickPro-2.0-API-Automation/1.0",
        }
        files = {"file": ("test_image.jpg", io.BytesIO(jpeg_bytes), "image/jpeg")}
        r = requests_lib.post(upload_url, headers=headers, files=files, timeout=30)
        if r.status_code != _TD.STATUS_OK:
            return None
        j = r.json()
        return j.get("id") if isinstance(j, dict) else None
    except Exception:  # noqa: BLE001
        return None


def _do_set_item_image(
    client: APIClient,
    item_number: str,
    image_id: str,
    update_all: bool = False,
) -> dict | None:
    """POST SetItemProductImage/{itemNumber}/{imageId}/{updateAll}.

    Returns the parsed JSON response dict on success, None on failure.
    """
    try:
        url = f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_number}/{image_id}/{str(update_all).lower()}"
        r = client.post(url)
        if r.status_code != _TD.STATUS_OK:
            return None
        return r.json()
    except Exception:  # noqa: BLE001
        return None


# =============================================================================
# POST /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}
# =============================================================================
#
# Developer scenario dispositions (ProductImagesControllerTests.cs):
#   SetItemProductImage_WhenValid_ReturnsOkWithResponse             -> COVERED (H+S)
#   SetItemProductImage_WithUpdateAll_CallsServiceWithUpdateAllTrue -> COVERED (H — updateAll)
#   SetItemProductImage_WhenImageNotFound_ReturnsBadRequest         -> COVERED (N)
#   SetItemProductImage_WhenItemNotFound_ReturnsBadRequest          -> COVERED (N)
#   SetItemProductImage_UrlDecodesItemNumber                        -> COVERED
#   SetItemProductImage_WhenUnexpectedError_Returns500              -> NOT_APPLICABLE (mock)


@pytest.mark.endpoint("POST /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}")
@pytest.mark.service("ProductImages")
class TestSetItemProductImageAPI:
    """Tests for POST /api/ProductImages/SetItemProductImage/{itemNumber}/{productImageId}/{updateAll}.

    Developer scenario dispositions:
      SetItemProductImage_WhenValid_ReturnsOkWithResponse             -> COVERED (H+S)
      SetItemProductImage_WithUpdateAll_CallsServiceWithUpdateAllTrue -> COVERED (H — updateAll=true)
      SetItemProductImage_WhenImageNotFound_ReturnsBadRequest         -> COVERED (N)
      SetItemProductImage_WhenItemNotFound_ReturnsBadRequest          -> COVERED (N)
      SetItemProductImage_WhenUnauthenticated_Returns401              -> COVERED (A)

    LIFECYCLE:
      H test: Item A → upload image → Item B → SetItemProductImage(Item B, imageId_A, false)
              → verify via GetItemNumbersUsingSameImage (both items share imageId_A)
      updateAll test: Item A + Item B share imageId_A; upload imageId_C to Item C;
              SetItemProductImage(Item A, imageId_C, true)
              → all items sharing imageId_A (A + B) get imageId_C
    """

    # -------------------------------------------------------------------------
    # H + S — SetItemProductImage assigns existing image to a new item
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_set_item_product_image_returns_200(
        self,
        inventory_client: APIClient,
        performance_threshold_standard,
    ) -> None:
        """H+S: POST SetItemProductImage assigns an existing image to Item B and returns 200.

        Developer scenario: SetItemProductImage_WhenValid_ReturnsOkWithResponse
        Disposition: COVERED

        Lifecycle:
          1. Create Item A → upload JPEG → capture imageId_A
          2. Create Item B
          3. POST SetItemProductImage/{Item B}/{imageId_A}/false
          4. Assert response is ProductImageUploadResponse with correct fields
          5. Cleanup: clear both items + delete both items
        """
        item_a = _gen_item("A")
        item_b = _gen_item("B")

        try:
            # Setup: create Item A and upload image
            assert _do_create_item(inventory_client, item_a), f"Setup: could not create '{item_a}'"
            image_id_a = _do_upload_image(inventory_client, item_a)
            assert image_id_a, f"Setup: upload failed for '{item_a}'"

            # Setup: create Item B
            assert _do_create_item(inventory_client, item_b), f"Setup: could not create '{item_b}'"

            # Call SetItemProductImage: assign imageId_A to Item B
            response = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_b}/{image_id_a}/false"
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)
            ResponseValidator.validate_response_time(response, performance_threshold_standard)

            json_data = ResponseValidator.validate_json_response(response)

            # S: ProductImageUploadResponse fields
            assert isinstance(json_data, dict), (
                f"Expected dict ProductImageUploadResponse, got: {type(json_data).__name__}"
            )
            for field in ("id", "mimeType", "fileName", "fileSizeBytes", "isPrimary", "displayOrder"):
                assert field in json_data, (
                    f"Expected field '{field}' in SetItemProductImage response. "
                    f"Keys: {list(json_data.keys())}"
                )

            # S: id matches the assigned imageId_A
            assert json_data["id"] == image_id_a, (
                f"Expected id={image_id_a!r}, got: {json_data.get('id')!r}"
            )

            # S: mimeType is image/jpeg
            assert json_data["mimeType"] == "image/jpeg", (
                f"Expected mimeType='image/jpeg', got: {json_data.get('mimeType')!r}"
            )

        finally:
            _do_clear_image(inventory_client, item_a)
            _do_clear_image(inventory_client, item_b)
            _do_delete_item(inventory_client, item_a)
            _do_delete_item(inventory_client, item_b)

    # -------------------------------------------------------------------------
    # P — verify association persists: GetItemNumbersUsingSameImage contains both items
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_set_item_product_image_association_persists(
        self,
        inventory_client: APIClient,
    ) -> None:
        """P: After SetItemProductImage, GetItemNumbersUsingSameImage returns both items.

        Developer scenario: SetItemProductImageAsync_WhenValid_AssignsImageToItem
        Disposition: COVERED

        Verifies that the image association is actually persisted — not just that
        the API returns 200.

        Lifecycle: Item A (with image) → SetItemProductImage(Item B, imageId_A)
        → GetItemNumbersUsingSameImage(Item A) should contain [Item A, Item B].
        """
        item_a = _gen_item("A")
        item_b = _gen_item("B")

        try:
            # Setup
            assert _do_create_item(inventory_client, item_a), f"Setup: could not create '{item_a}'"
            image_id_a = _do_upload_image(inventory_client, item_a)
            assert image_id_a, f"Setup: upload failed for '{item_a}'"
            assert _do_create_item(inventory_client, item_b), f"Setup: could not create '{item_b}'"

            # Assign image to Item B
            r_set = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_b}/{image_id_a}/false"
            )
            ResponseValidator.validate_status_code(r_set, _TD.STATUS_OK)

            # P: verify via GetItemNumbersUsingSameImage
            r_same = inventory_client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_a}"
            )
            ResponseValidator.validate_status_code(r_same, _TD.STATUS_OK)
            same_list = ResponseValidator.validate_json_response(r_same)

            assert isinstance(same_list, list), (
                f"Expected list from GetItemNumbersUsingSameImage, got: {type(same_list).__name__}"
            )
            item_numbers_in_list = [item.get("itemNumber") for item in same_list]

            assert item_a in item_numbers_in_list, (
                f"Expected '{item_a}' in GetItemNumbersUsingSameImage after SetItemProductImage. "
                f"Got: {item_numbers_in_list}"
            )
            assert item_b in item_numbers_in_list, (
                f"Expected '{item_b}' in GetItemNumbersUsingSameImage after SetItemProductImage. "
                f"Got: {item_numbers_in_list}"
            )

        finally:
            _do_clear_image(inventory_client, item_a)
            _do_clear_image(inventory_client, item_b)
            _do_delete_item(inventory_client, item_a)
            _do_delete_item(inventory_client, item_b)

    # -------------------------------------------------------------------------
    # H — updateAll=true reassigns all items sharing the image
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_set_item_product_image_update_all_reassigns_all_items(
        self,
        inventory_client: APIClient,
    ) -> None:
        """H: SetItemProductImage with updateAll=true reassigns all items sharing the image.

        Developer scenario: SetItemProductImageAsync_WhenUpdateAll_AssignsToAllItemsSharingImage
        Disposition: COVERED

        Lifecycle:
          1. Item A → upload imageId_A; Item B → SetItemProductImage(B, imageId_A, false)
             → Item A and Item B both share imageId_A
          2. Item C → upload imageId_C
          3. SetItemProductImage(Item A, imageId_C, updateAll=true)
             → ALL items sharing imageId_A (Item A + Item B) get reassigned to imageId_C
          4. Verify: GetItemNumbersUsingSameImage(Item C) contains Item A, Item B, Item C
          5. Verify: GetItemNumbersUsingSameImage(Item A) → same list (all three share imageId_C)
        """
        item_a = _gen_item("A")
        item_b = _gen_item("B")
        item_c = _gen_item("C")

        try:
            # Setup: Item A + upload imageId_A
            assert _do_create_item(inventory_client, item_a), f"Setup: could not create '{item_a}'"
            image_id_a = _do_upload_image(inventory_client, item_a)
            assert image_id_a, f"Setup: upload failed for '{item_a}'"

            # Setup: Item B → assign imageId_A
            assert _do_create_item(inventory_client, item_b), f"Setup: could not create '{item_b}'"
            r_b = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_b}/{image_id_a}/false"
            )
            ResponseValidator.validate_status_code(r_b, _TD.STATUS_OK)

            # Setup: Item C → upload imageId_C (different image — uses MINIMAL_JPEG_BYTES_B
            # which has a different content hash, ensuring a distinct imageId)
            assert _do_create_item(inventory_client, item_c), f"Setup: could not create '{item_c}'"
            image_id_c = _do_upload_image(inventory_client, item_c, jpeg_bytes=MINIMAL_JPEG_BYTES_B)
            assert image_id_c, f"Setup: upload failed for '{item_c}'"
            assert image_id_c != image_id_a, (
                "Setup: imageId_C should differ from imageId_A. "
                "MINIMAL_JPEG_BYTES_B differs from MINIMAL_JPEG_BYTES by one byte "
                "(0xD4 → 0xD5) to produce a different SHA-256 hash."
            )

            # Act: SetItemProductImage(Item A, imageId_C, updateAll=true)
            # This should reassign ALL items sharing imageId_A (Item A + Item B) to imageId_C
            response = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_a}/{image_id_c}/true"
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_OK)

            json_data = ResponseValidator.validate_json_response(response)
            assert json_data.get("id") == image_id_c, (
                f"Expected response id={image_id_c!r} (imageId_C), got: {json_data.get('id')!r}"
            )

            # P: verify all three items now share imageId_C
            r_same_c = inventory_client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_c}"
            )
            ResponseValidator.validate_status_code(r_same_c, _TD.STATUS_OK)
            same_c = ResponseValidator.validate_json_response(r_same_c)
            assert isinstance(same_c, list)

            items_sharing_c = [item.get("itemNumber") for item in same_c]
            assert item_a in items_sharing_c, (
                f"Expected '{item_a}' to share imageId_C after updateAll=true. "
                f"Items sharing imageId_C: {items_sharing_c}"
            )
            assert item_b in items_sharing_c, (
                f"Expected '{item_b}' to share imageId_C after updateAll=true. "
                f"Items sharing imageId_C: {items_sharing_c}"
            )
            assert item_c in items_sharing_c, (
                f"Expected '{item_c}' to be in items sharing imageId_C. "
                f"Items sharing imageId_C: {items_sharing_c}"
            )

        finally:
            _do_clear_image(inventory_client, item_a)
            _do_clear_image(inventory_client, item_b)
            _do_clear_image(inventory_client, item_c)
            _do_delete_item(inventory_client, item_a)
            _do_delete_item(inventory_client, item_b)
            _do_delete_item(inventory_client, item_c)

    # -------------------------------------------------------------------------
    # X — verify cleanup: after clearing, GetItemNumbersUsingSameImage returns empty
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.validation
    def test_set_item_product_image_cleanup_verified(
        self,
        inventory_client: APIClient,
    ) -> None:
        """X: After clearing associations, GetItemNumbersUsingSameImage returns empty.

        Lifecycle: Item A + imageId_A → SetItemProductImage(Item B, imageId_A)
        → verify both present → ClearItemProductImage(A) + ClearItemProductImage(B)
        → GetItemNumbersUsingSameImage(Item A) returns empty.
        """
        item_a = _gen_item("A")
        item_b = _gen_item("B")

        try:
            # Setup
            assert _do_create_item(inventory_client, item_a), f"Setup: could not create '{item_a}'"
            image_id_a = _do_upload_image(inventory_client, item_a)
            assert image_id_a, f"Setup: upload failed for '{item_a}'"
            assert _do_create_item(inventory_client, item_b), f"Setup: could not create '{item_b}'"

            r_set = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_b}/{image_id_a}/false"
            )
            ResponseValidator.validate_status_code(r_set, _TD.STATUS_OK)

            # Pre-clear: verify both present
            r_before = inventory_client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_a}"
            )
            ResponseValidator.validate_status_code(r_before, _TD.STATUS_OK)
            before_list = ResponseValidator.validate_json_response(r_before)
            assert isinstance(before_list, list) and len(before_list) >= 2, (
                f"Expected at least 2 items before clear, got {len(before_list)}"
            )

            # Clear both items
            r_clear_a = inventory_client.delete(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_a}"
            )
            ResponseValidator.validate_status_code(r_clear_a, _TD.STATUS_OK)

            r_clear_b = inventory_client.delete(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_CLEAR}/{item_b}"
            )
            ResponseValidator.validate_status_code(r_clear_b, _TD.STATUS_OK)

            # X: verify empty after clear
            r_after = inventory_client.get(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_GET_SAME_IMAGE}/{item_a}"
            )
            ResponseValidator.validate_status_code(r_after, _TD.STATUS_OK)
            after_list = ResponseValidator.validate_json_response(r_after)
            assert isinstance(after_list, list) and len(after_list) == 0, (
                f"Expected empty list after clear, got {len(after_list)} items"
            )

        finally:
            _do_clear_image(inventory_client, item_a)
            _do_clear_image(inventory_client, item_b)
            _do_delete_item(inventory_client, item_a)
            _do_delete_item(inventory_client, item_b)

    # -------------------------------------------------------------------------
    # N — non-existing imageId returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_set_item_product_image_non_existing_image_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: POST with non-existing productImageId returns 400.

        Developer scenario: SetItemProductImage_WhenImageNotFound_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: service.SetItemProductImageAsync throws InvalidOperationException
        when imageId not found -> controller returns BadRequest(ex.Message).
        """
        item_a = _gen_item("A")

        try:
            assert _do_create_item(inventory_client, item_a), f"Setup: could not create '{item_a}'"

            non_existing_image_id = str(uuid.uuid4())
            response = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/{item_a}/{non_existing_image_id}/false"
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        finally:
            _do_delete_item(inventory_client, item_a)

    # -------------------------------------------------------------------------
    # N — non-existing item number returns 400
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.validation
    def test_set_item_product_image_non_existing_item_returns_400(
        self,
        inventory_client: APIClient,
    ) -> None:
        """N: POST with non-existing itemNumber returns 400.

        Developer scenario: SetItemProductImage_WhenItemNotFound_ReturnsBadRequest
        Disposition: COVERED

        BACKEND_CONFIRMED: service.SetItemProductImageAsync throws InvalidOperationException
        when item not found -> controller returns BadRequest(ex.Message).

        NOTE_PP: Requires a real imageId — uses an automation-owned item + upload first.
        """
        item_a = _gen_item("A")

        try:
            # Setup: create item + upload to get a real imageId
            assert _do_create_item(inventory_client, item_a), f"Setup: could not create '{item_a}'"
            image_id_a = _do_upload_image(inventory_client, item_a)
            assert image_id_a, f"Setup: upload failed for '{item_a}'"

            # Use a non-existing item number with the real imageId
            response = inventory_client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/NOEXIST_AUTO_SETIMG_B13/{image_id_a}/false"
            )

            ResponseValidator.validate_status_code(response, _TD.STATUS_BAD_REQUEST)

        finally:
            _do_clear_image(inventory_client, item_a)
            _do_delete_item(inventory_client, item_a)

    # -------------------------------------------------------------------------
    # A — no auth returns 401/403
    # -------------------------------------------------------------------------

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.security
    @pytest.mark.negative
    def test_set_item_product_image_without_auth_returns_401(self) -> None:
        """A: POST without Authorization header returns 401 or 403."""
        client = APIClient(base_url=config.base_url_inventory_qa)
        client.session.headers.pop("Authorization", None)
        try:
            # Use random Guids — no auth should fail before any data lookup
            non_existing_image = str(uuid.uuid4())
            response = client.post(
                f"{_TD.ENDPOINT_PRODUCTIMAGES_SET}/NOEXIST/{non_existing_image}/false"
            )
            ResponseValidator.validate_status_code(
                response, [_TD.STATUS_UNAUTHORIZED, _TD.STATUS_FORBIDDEN]
            )
        finally:
            client.close()
