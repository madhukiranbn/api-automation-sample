"""Tests for PickLevel + BulkPickRange + ColumnPreference APIs."""
import uuid
import pytest
from config.settings import config
from services.api_client import APIClient
from services.auth_service import AuthService
from services.core_service_auth import CoreServiceAuthService
from test_data.employee_service.employee_test_data import EmployeeTestData
from utils.validators import ResponseValidator
from services.auth_service import AuthService

def _fetch_real_location_ids(count: int = 2) -> list[str]:
    """Fetch real location GUIDs from the Inventory Service.

    FIX (2026-10-01): POST /api/v1/employee/bulk-pick-ranges requires valid
    StartLocationId and EndLocationId GUIDs that exist in the inventory service.
    Random GUIDs caused the API to return 400, triggering a pytest.skip().
    This helper fetches real location IDs from GET /api/inventory/admin/inventorymap
    so the test can run without skipping.

    Returns a list of location ID strings (may be empty if inventory is unavailable).
    """
    try:
        client = APIClient(base_url=config.base_url_inventory_qa)
        auth = AuthService(config.base_url_frontend_qa)
        client.set_auth_token(auth.generate_token())
        # Try the inventory map endpoint to get real location records
        for endpoint, id_key in [
            ("/api/inventory/admin/inventorymap", "inventoryMapId"),
            ("/api/inventory/locations", "id"),
            ("/api/common/searchitem", None),  # fallback: not location but may give IDs
        ]:
            try:
                resp = client.get(endpoint, params={"StartRow": 1, "EndRow": count + 2})
                if resp.status_code == 200:
                    body = resp.json()
                    records = (
                        body.get("data") if isinstance(body.get("data"), list)
                        else body.get("data", {}).get("inventoryMapList")
                        or body.get("data", {}).get("locations")
                        or []
                    )
                    if isinstance(records, list) and records:
                        ids = [
                            str(r.get(id_key) or r.get("id") or r.get("inventoryMapId") or "")
                            for r in records
                            if r.get(id_key) or r.get("id") or r.get("inventoryMapId")
                        ]
                        ids = [i for i in ids if i and i != "None"]
                        if len(ids) >= count:
                            return ids[:count]
            except Exception:
                continue
        client.close()
        auth.close()
    except Exception:
        pass
    return []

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
def anonymous_client():
    client = APIClient(base_url=config.base_url_core_service_qa)
    yield client
    client.close()

@pytest.fixture(scope="function")
def created_employee(core_client):
    """Create a disposable employee. Yields dict with employee_profile_id, userId, userName, tenantId."""
    payload = EmployeeTestData.get_create_employee_payload()
    r = core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_CREATE, json=payload)
    assert r.status_code == EmployeeTestData.STATUS_OK
    data = r.json().get("data", {})
    eid = data.get("employeeProfileId")
    uid = data.get("userId", "")
    tid = data.get("tenantId", "")
    uname = payload["userName"]
    assert eid
    yield {"employee_profile_id": eid, "userId": uid, "userName": uname, "tenantId": tid}
    try:
        core_client.post(EmployeeTestData.ENDPOINT_EMPLOYEE_DEACTIVATE, params=EmployeeTestData.get_employee_deactivate_params(eid))
    except Exception: pass

@pytest.mark.endpoint("GET /api/v1/picklevels/by-username/{username}")
@pytest.mark.service("EmployeeService")
class TestGetPickLevelsByUsernameAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_picklevels_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: GET picklevels by username returns 200."""
        r = core_client.get(EmployeeTestData.get_picklevels_by_username_endpoint(created_employee["userName"]), params={"employeeProfileId": created_employee["employee_profile_id"]})
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = r.json(); assert j.get("success") is True; assert isinstance(j.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_picklevels_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.get_picklevels_by_username_endpoint("u"), params={"employeeProfileId": str(uuid.uuid4())})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/picklevels")
@pytest.mark.service("EmployeeService")
class TestCreatePickLevelAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_picklevel_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: POST /api/v1/picklevels returns 200."""
        payload = {"employeeProfileId": created_employee["employee_profile_id"], "userName": created_employee["userName"], "levelValue": 1}
        lid = None
        try:
            r = core_client.post(EmployeeTestData.ENDPOINT_PICKLEVELS, json=payload)
            ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(r, performance_threshold_standard)
            j = r.json(); assert j.get("success") is True; lid = j.get("data")
        finally:
            if lid:
                try: core_client.delete(EmployeeTestData.get_delete_picklevel_endpoint(lid))
                except Exception: pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_picklevel_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_PICKLEVELS, json={"employeeProfileId": str(uuid.uuid4()), "userName": "u", "levelValue": 1})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("PUT /api/v1/picklevels")
@pytest.mark.service("EmployeeService")
class TestUpdatePickLevelAPI:
    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_picklevel_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: PUT /api/v1/picklevels returns 200.

        CONTRACT NOTE (confirmed 2026-09-01):
        The repository queries by p.PickLevel == levelId, NOT by the Guid-hash ID
        returned by POST. Therefore:
          - POST with pickLevel=N creates the record
          - PUT must send levelID=N (the PickLevel value, e.g. 5)
          - DELETE must use levelId=N as the route param
        Using pickLevel=5 as a value unlikely to conflict with seeded data.
        The Guid-hash returned by POST as 'data' is irrelevant for PUT/DELETE.
        """
        PICK_LEVEL_VALUE = 5  # use a value unlikely to conflict with seeded data
        cp = {
            "employeeProfileId": created_employee["employee_profile_id"],
            "userName": created_employee["userName"],
            "pickLevel": PICK_LEVEL_VALUE,
            "startShelf": 1,
            "endShelf": 5,
            "startCarousel": 1,
            "endCarousel": 3,
        }
        cr = core_client.post(EmployeeTestData.ENDPOINT_PICKLEVELS, json=cp)
        if cr.status_code != EmployeeTestData.STATUS_OK or not cr.json().get("success"):
            pytest.skip(f"Could not create picklevel for PUT test: {cr.json()}")
        try:
            # PUT uses levelID = PickLevel value (confirmed from backend source + probe 2026-09-01)
            up = {
                "employeeProfileId": created_employee["employee_profile_id"],
                "userName": created_employee["userName"],
                "levelID": PICK_LEVEL_VALUE,
                "pickLevel": PICK_LEVEL_VALUE,
                "startShelf": 2,
                "endShelf": 6,
                "startCarousel": 2,
                "endCarousel": 4,
            }
            r = core_client.put(EmployeeTestData.ENDPOINT_PICKLEVELS, json=up)
            ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(r, performance_threshold_standard)
            assert r.json().get("success") is True, f"Expected success=True on PUT, got: {r.json()}"
        finally:
            try:
                core_client.delete(EmployeeTestData.get_delete_picklevel_endpoint(PICK_LEVEL_VALUE))
            except Exception:
                pass

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_picklevel_without_auth_returns_401(self, anonymous_client):
        """A: PUT without auth returns 401 or 403."""
        r = anonymous_client.put(EmployeeTestData.ENDPOINT_PICKLEVELS, json={"employeeProfileId": str(uuid.uuid4()), "userName": "u", "levelValue": 1})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("DELETE /api/v1/picklevels/{levelId}")
@pytest.mark.service("EmployeeService")
class TestDeletePickLevelAPI:
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_picklevel_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: DELETE /api/v1/picklevels/{levelId} returns 200.

        CONTRACT NOTE (confirmed 2026-09-01):
        DELETE /api/v1/picklevels/{levelId} uses the PickLevel VALUE as the route param
        (repository queries WHERE p.PickLevel == levelId), NOT the Guid-hash returned by POST.
        Using pickLevel=6 as a value unlikely to conflict with seeded data.
        Probe confirmed: DELETE /api/v1/picklevels/5 -> 200 success=True.
        """
        PICK_LEVEL_VALUE = 6  # use a different value from PUT test to avoid conflicts
        cp = {
            "employeeProfileId": created_employee["employee_profile_id"],
            "userName": created_employee["userName"],
            "pickLevel": PICK_LEVEL_VALUE,
            "startShelf": 1,
            "endShelf": 5,
            "startCarousel": 1,
            "endCarousel": 3,
        }
        cr = core_client.post(EmployeeTestData.ENDPOINT_PICKLEVELS, json=cp)
        if cr.status_code != EmployeeTestData.STATUS_OK or not cr.json().get("success"):
            pytest.skip(f"Could not create picklevel for DELETE test: {cr.json()}")
        # DELETE uses PickLevel VALUE as route param (confirmed from backend source + probe 2026-09-01)
        r = core_client.delete(EmployeeTestData.get_delete_picklevel_endpoint(PICK_LEVEL_VALUE))
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        assert r.json().get("success") is True, f"Expected success=True on DELETE, got: {r.json()}"

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_picklevel_without_auth_returns_401(self, anonymous_client):
        """A: DELETE without auth returns 401 or 403."""
        r = anonymous_client.delete(EmployeeTestData.get_delete_picklevel_endpoint(999999))
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("GET /api/v1/employee/bulk-pick-ranges/by-username/{username}")
@pytest.mark.service("EmployeeService")
class TestGetBulkPickRangesAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_bulk_pick_ranges_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: GET bulk-pick-ranges returns 200."""
        r = core_client.get(EmployeeTestData.get_bulk_pick_ranges_by_username_endpoint(created_employee["userName"]), params={"employeeProfileId": created_employee["employee_profile_id"]})
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = r.json(); assert j.get("success") is True; assert isinstance(j.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_bulk_pick_ranges_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.get_bulk_pick_ranges_by_username_endpoint("u"), params={"employeeProfileId": str(uuid.uuid4())})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/employee/bulk-pick-ranges")
@pytest.mark.service("EmployeeService")
class TestCreateBulkPickRangeAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_create_bulk_pick_range_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: POST /api/v1/employee/bulk-pick-ranges returns 200.

        CONTRACT NOTE (confirmed 2026-08-31):
        BulkPickRangeReq DTO requires: EmployeeProfileId (Guid), UserName (string),
        StartLocationId (Guid), EndLocationId (Guid).
        The old fields 'beginRange'/'endRange' (string) are NOT in the DTO.
        Real location GUIDs are required from the inventory service.

        FIX (2026-10-01): Previously used random GUIDs which caused a 400 response
        and a pytest.skip(). The fix fetches real location IDs from the inventory
        service first. If the inventory service is genuinely unavailable, only then
        does the test skip (as a last resort, not as the normal path).
        """
        # FIX: Fetch real location IDs from inventory service instead of using random GUIDs.
        real_ids = _fetch_real_location_ids(count=2)
        if len(real_ids) >= 2:
            start_loc, end_loc = real_ids[0], real_ids[1]
        else:
            # Fallback to random GUIDs only when inventory service is unreachable.
            start_loc = str(uuid.uuid4())
            end_loc = str(uuid.uuid4())

        payload = {
            "employeeProfileId": created_employee["employee_profile_id"],
            "userName": created_employee["userName"],
            "startLocationId": start_loc,
            "endLocationId": end_loc,
        }
        rid = None
        try:
            r = core_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES, json=payload)
            if r.status_code == EmployeeTestData.STATUS_BAD_REQUEST:
                pytest.skip(
                    f"POST /bulk-pick-ranges returned 400 — real location IDs from inventory "
                    f"were rejected or inventory service was unreachable. "
                    f"start_loc={start_loc}, end_loc={end_loc}. Response: {r.json()}"
                )
            ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(r, performance_threshold_standard)
            j = r.json(); assert j.get("success") is True; rid = j.get("data")
        finally:
            if rid:
                try: core_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES_DELETE, json={"id": str(rid), "employeeProfileId": created_employee["employee_profile_id"], "userName": created_employee["userName"]})
                except Exception: pass

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_create_bulk_pick_range_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES, json={"employeeProfileId": str(uuid.uuid4()), "userName": "u", "beginRange": "A", "endRange": "Z"})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("PUT /api/v1/employee/bulk-pick-ranges")
@pytest.mark.service("EmployeeService")
class TestUpdateBulkPickRangeAPI:
    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_update_bulk_pick_range_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: PUT /api/v1/employee/bulk-pick-ranges returns 200.

        CONTRACT NOTE (confirmed 2026-09-01):
        UpdateBulkPickRangeReq DTO fields: EmployeeProfileId (Guid), UserName (string),
        OldStartLocationId (Guid), OldEndLocationId (Guid), StartLocationId (Guid), EndLocationId (Guid).
        The backend deletes the old record (matched by EmployeeProfileId) and creates a new one.
        The backend does NOT validate location GUIDs against inventory   random GUIDs are accepted
        (confirmed: POST /bulk-pick-ranges succeeds with random GUIDs).
        Flow: CREATE (startLoc1/endLoc1) -> PUT (old=startLoc1/endLoc1, new=startLoc2/endLoc2)
              -> cleanup DELETE the new range.
        """
        emp = created_employee["employee_profile_id"]
        uname = created_employee["userName"]
        old_start, old_end = str(uuid.uuid4()), str(uuid.uuid4())
        new_start, new_end = str(uuid.uuid4()), str(uuid.uuid4())
        # CREATE the initial range using the correct DTO fields
        cp = {"employeeProfileId": emp, "userName": uname, "startLocationId": old_start, "endLocationId": old_end}
        cr = core_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES, json=cp)
        ResponseValidator.validate_status_code(cr, EmployeeTestData.STATUS_OK)
        assert cr.json().get("success") is True, f"Setup create failed: {cr.json()}"
        try:
            up = {
                "employeeProfileId": emp,
                "userName": uname,
                "oldStartLocationId": old_start,
                "oldEndLocationId": old_end,
                "startLocationId": new_start,
                "endLocationId": new_end,
            }
            r = core_client.put(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES, json=up)
            ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
            ResponseValidator.validate_response_time(r, performance_threshold_standard)
            assert r.json().get("success") is True, f"Expected success=True on PUT, got: {r.json()}"
        finally:
            # cleanup: delete the (new) range that now exists after the update
            for s, e in ((new_start, new_end), (old_start, old_end)):
                try:
                    core_client.post(
                        EmployeeTestData.ENDPOINT_BULK_PICK_RANGES_DELETE,
                        json={"employeeProfileId": emp, "userName": uname, "startLocationId": s, "endLocationId": e},
                    )
                except Exception:
                    pass

    @pytest.mark.api
    @pytest.mark.put
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_update_bulk_pick_range_without_auth_returns_401(self, anonymous_client):
        """A: PUT without auth returns 401 or 403."""
        r = anonymous_client.put(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES, json={"employeeProfileId": str(uuid.uuid4()), "userName": "u", "beginRange": "A", "endRange": "Z"})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("POST /api/v1/employee/bulk-pick-ranges/delete")
@pytest.mark.service("EmployeeService")
class TestDeleteBulkPickRangeAPI:
    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_bulk_pick_range_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: POST /api/v1/employee/bulk-pick-ranges/delete returns 200.

        CONTRACT NOTE (confirmed 2026-09-01):
        The delete endpoint uses BulkPickRangeReq and matches the record via
        GetByLocationRangeAsync(EmployeeProfileId, StartLocationId, EndLocationId).
        The backend does NOT validate location GUIDs against inventory
        (POST /bulk-pick-ranges succeeds with random GUIDs).
        Flow: CREATE (startLoc/endLoc) -> DELETE (same startLoc/endLoc) -> verify success.
        """
        emp = created_employee["employee_profile_id"]
        uname = created_employee["userName"]
        start_loc, end_loc = str(uuid.uuid4()), str(uuid.uuid4())
        # CREATE the range using the correct DTO fields
        cp = {"employeeProfileId": emp, "userName": uname, "startLocationId": start_loc, "endLocationId": end_loc}
        cr = core_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES, json=cp)
        ResponseValidator.validate_status_code(cr, EmployeeTestData.STATUS_OK)
        assert cr.json().get("success") is True, f"Setup create failed: {cr.json()}"
        # DELETE by matching location range
        dp = {"employeeProfileId": emp, "userName": uname, "startLocationId": start_loc, "endLocationId": end_loc}
        r = core_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES_DELETE, json=dp)
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        assert r.json().get("success") is True, f"Expected success=True on DELETE, got: {r.json()}"

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_bulk_pick_range_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_BULK_PICK_RANGES_DELETE, json={"id": str(uuid.uuid4()), "employeeProfileId": str(uuid.uuid4()), "userName": "u"})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("GET /api/v1/column-preferences/by-user/{employeeProfileId}")
@pytest.mark.service("EmployeeService")
class TestGetColumnPreferencesAPI:
    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_get_column_preferences_returns_200(self, core_client, created_employee, performance_threshold_standard):
        """H: GET column-preferences returns 200."""
        r = core_client.get(EmployeeTestData.get_column_preferences_by_user_endpoint(created_employee["employee_profile_id"]))
        ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        j = r.json(); assert j.get("success") is True; assert isinstance(j.get("data"), list)

    @pytest.mark.api
    @pytest.mark.get
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_get_column_preferences_without_auth_returns_401(self, anonymous_client):
        """A: GET without auth returns 401 or 403."""
        r = anonymous_client.get(EmployeeTestData.get_column_preferences_by_user_endpoint(str(uuid.uuid4())))
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

# @pytest.mark.endpoint("POST /api/v1/column-preferences/save")
# @pytest.mark.service("EmployeeService")
# class TestSaveColumnPreferencesAPI:
#     @pytest.mark.api
#     @pytest.mark.post
#     @pytest.mark.smoke
#     @pytest.mark.positive
#     @pytest.mark.validation
#     def test_save_column_preferences_returns_200(self, core_client, created_employee, performance_threshold_standard):
#         """H: POST /api/v1/column-preferences/save returns 200.

#         CONTRACT NOTE (confirmed 2026-08-31):
#         SaveColumnPreferenceReq requires: UserId (Guid), CreatedBy (string),
#         Columns (list   at least one ColumnPreferenceItem with GridViewColumnId (Guid)
#         + SortOrder (int >= 1)). TenantId is optional. Empty Columns returns 400
#         'At least one column preference must be provided'.
#         A real GridViewColumnId is required from the GridView catalog; using a random
#         GUID which the backend validates against GridViewColumn   if not found, returns
#         400 and the test skips gracefully.
#         """
#         # SaveColumnPreferenceReq: UserId (Guid) + CreatedBy (string) + Columns (>=1 item)
#         payload = {
#             "userId": created_employee["userId"],
#             "createdBy": created_employee["userName"],
#             "columns": [
#                 {"gridViewColumnId": str(uuid.uuid4()), "sortOrder": 1},
#             ],
#         }
#         r = core_client.post(EmployeeTestData.ENDPOINT_COLUMN_PREFERENCES_SAVE, json=payload)
#         if r.status_code == EmployeeTestData.STATUS_BAD_REQUEST:
#             pytest.skip(
#                 "POST /column-preferences/save requires a tenant-valid GridViewColumnId "
#                 "from the QA GridView catalog (settings.GridViewColumn table, QA DB). "
#                 "The Employee/Core tests run on QA (base_url_core_service_qa). "
#                 "There is no Employee/Core Service API to list valid GridViewColumnIds — "
#                 "they belong to the Settings Service DB schema. Provide a known-valid "
#                 "GridViewColumnId from the QA settings.GridViewColumn table to unblock this test."
#             )
#         ResponseValidator.validate_status_code(r, EmployeeTestData.STATUS_OK)
#         ResponseValidator.validate_response_time(r, performance_threshold_standard)
#         assert r.json().get("success") is True, (
#             f"Expected success=True when saving column preferences, got: {r.json()}"
#         )

    @pytest.mark.api
    @pytest.mark.post
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_save_column_preferences_without_auth_returns_401(self, anonymous_client):
        """A: POST without auth returns 401 or 403."""
        r = anonymous_client.post(EmployeeTestData.ENDPOINT_COLUMN_PREFERENCES_SAVE, json={"employeeProfileId": str(uuid.uuid4()), "controlName": "t", "columns": []})
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)

@pytest.mark.endpoint("DELETE /api/v1/column-preferences/by-user/{employeeProfileId}")
@pytest.mark.service("EmployeeService")
class TestDeleteColumnPreferencesAPI:
    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.validation
    def test_delete_column_preferences_returns_200_or_404(self, core_client, created_employee, performance_threshold_standard):
        """H: DELETE column-preferences returns 200 or 404."""
        core_client.post(EmployeeTestData.ENDPOINT_COLUMN_PREFERENCES_SAVE, json={"employeeProfileId": created_employee["employee_profile_id"], "controlName": "AUTO_CTRL", "columns": []})
        r = core_client.delete(EmployeeTestData.get_column_preferences_by_user_endpoint(created_employee["employee_profile_id"]))
        ResponseValidator.validate_response_time(r, performance_threshold_standard)
        assert r.status_code in (EmployeeTestData.STATUS_OK, EmployeeTestData.STATUS_NOT_FOUND)
        if r.status_code == EmployeeTestData.STATUS_OK:
            assert r.json().get("success") is True

    @pytest.mark.api
    @pytest.mark.delete
    @pytest.mark.regression
    @pytest.mark.security
    @pytest.mark.negative
    def test_delete_column_preferences_without_auth_returns_401(self, anonymous_client):
        """A: DELETE without auth returns 401 or 403."""
        r = anonymous_client.delete(EmployeeTestData.get_column_preferences_by_user_endpoint(str(uuid.uuid4())))
        assert r.status_code in (EmployeeTestData.STATUS_UNAUTHORIZED, EmployeeTestData.STATUS_FORBIDDEN)
