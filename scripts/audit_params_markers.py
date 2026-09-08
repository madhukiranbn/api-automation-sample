"""Audit pytest markers on all BulkPro Params API test files."""
import ast
import os

FILES = [
    "tests/bulkpro_service/test_bulkpro_params_get_api.py",
    "tests/bulkpro_service/test_bulkpro_params_post_api.py",
    "tests/bulkpro_service/test_bulkpro_params_put_api.py",
    "tests/bulkpro_service/test_bulkpro_params_patch_api.py",
    "tests/bulkpro_service/test_bulkpro_params_paged_get_api.py",
    "tests/bulkpro_service/test_bulkpro_param_by_name_get_api.py",
]

HTTP_MARKERS = {"get", "post", "put", "patch", "delete"}
TYPE_MARKERS = {"positive", "negative", "security", "performance"}


def get_markers(decorator_list):
    markers = set()
    for dec in decorator_list:
        if not isinstance(dec, ast.Call):
            continue
        func = dec.func
        # pytest.mark.xxx(...)
        if (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Attribute)
            and func.value.attr == "mark"
        ):
            markers.add(func.attr)
    return markers


for fpath in FILES:
    src = open(fpath).read()
    tree = ast.parse(src)
    print(f"\n=== {os.path.basename(fpath)} ===")

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            markers = get_markers(node.decorator_list)
            issues = []
            if "api" not in markers:
                issues.append("missing:api")
            if not (markers & HTTP_MARKERS):
                issues.append("missing:http_method")
            if "service" not in markers:
                issues.append("missing:service")
            if "endpoint" not in markers:
                issues.append("missing:endpoint")
            status = "OK" if not issues else "ISSUES=" + ",".join(issues)
            print(f"  CLASS {node.name}: {sorted(markers)} [{status}]")

        elif isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            markers = get_markers(node.decorator_list)
            issues = []
            if "api" not in markers:
                issues.append("missing:api")
            if not (markers & HTTP_MARKERS):
                issues.append("missing:http_method")
            if not (markers & TYPE_MARKERS):
                issues.append("missing:positive/negative/security")
            if "validation" not in markers and "security" not in markers:
                issues.append("missing:validation")
            status = "OK" if not issues else "ISSUES=" + ",".join(issues)
            print(f"    {node.name}: {sorted(markers)} [{status}]")
