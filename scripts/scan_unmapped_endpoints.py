#!/usr/bin/env python
"""
Scan ALL test files and extract endpoint information.
Identifies unmapped files and generates _FILE_TO_ENDPOINT entries.
"""
import ast
import re
import sys
import os
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import existing mappings
from utils.coverage_metrics_report import _FILE_TO_ENDPOINT, _NON_API_FILES


def extract_endpoint_from_source(source: str, file_path: Path) -> list:
    """Extract endpoint URLs from test file source code."""
    endpoints = []
    
    # Pattern 1: Look for ENDPOINT constants
    ep_patterns = [
        r'ENDPOINT\w*\s*=\s*["\']([^"\']+)["\']',
        r'endpoint\s*=\s*["\']([^"\']+)["\']',
        r'url\s*=\s*["\']([^"\']+)["\']',
        r'path\s*=\s*["\']([^"\']+)["\']',
    ]
    
    for pattern in ep_patterns:
        matches = re.findall(pattern, source)
        for m in matches:
            if m.startswith('/api/') or m.startswith('/settings/') or m.startswith('/connect/'):
                endpoints.append(m)
    
    # Pattern 2: Look for f-string URLs in client calls
    client_patterns = [
        r'\.get\(\s*f?["\']([^"\']+)["\']',
        r'\.post\(\s*f?["\']([^"\']+)["\']',
        r'\.put\(\s*f?["\']([^"\']+)["\']',
        r'\.patch\(\s*f?["\']([^"\']+)["\']',
        r'\.delete\(\s*f?["\']([^"\']+)["\']',
    ]
    
    for pattern in client_patterns:
        matches = re.findall(pattern, source)
        for m in matches:
            clean = m.replace('{', '{').replace('}', '}')
            if clean.startswith('/api/') or clean.startswith('/settings/') or clean.startswith('/connect/'):
                endpoints.append(clean)
    
    # Pattern 3: Look for @pytest.mark.endpoint
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if (isinstance(node.func, ast.Attribute) and 
                node.func.attr == "endpoint" and
                node.args and isinstance(node.args[0], ast.Constant)):
                endpoints.append(str(node.args[0].value))
    
    return list(set(endpoints))


def infer_method_from_filename(filename: str) -> str:
    """Infer HTTP method from filename."""
    name = filename.lower()
    if '_get_' in name or name.startswith('test_get_'):
        return 'GET'
    if '_post_' in name or name.startswith('test_post_') or 'create' in name:
        return 'POST'
    if '_put_' in name or name.startswith('test_put_') or 'update' in name:
        return 'PUT'
    if '_patch_' in name or name.startswith('test_patch_'):
        return 'PATCH'
    if '_delete_' in name or name.startswith('test_delete_'):
        return 'DELETE'
    return 'UNKNOWN'


def main():
    tests_dir = Path("tests")
    all_files = sorted(tests_dir.rglob("test_*.py"))
    
    mapped_files = set(_FILE_TO_ENDPOINT.keys())
    non_api_files = set(_NON_API_FILES)
    
    unmapped = []
    mapped_count = 0
    total_api_files = 0
    
    print(f"{'='*100}")
    print(f"FRAMEWORK SCAN REPORT")
    print(f"{'='*100}")
    print(f"\nTotal test files found: {len(all_files)}")
    
    # Group by service
    by_service = defaultdict(list)
    
    for f in all_files:
        fname = f.name
        # Determine service
        parts = f.parts
        service = "unknown"
        for p in parts:
            if p in ("order_service", "settings_service", "bulkpro_service", 
                     "inventory_service", "auth", "unit"):
                service = p
                break
        by_service[service].append(f)
        
        if fname in non_api_files:
            continue
        
        total_api_files += 1
        
        if fname in mapped_files:
            mapped_count += 1
        else:
            # Try to extract endpoint
            try:
                source = f.read_text(encoding='utf-8', errors='replace')
                endpoints = extract_endpoint_from_source(source, f)
                method = infer_method_from_filename(fname)
                unmapped.append({
                    'file': fname,
                    'path': str(f),
                    'service': service,
                    'method': method,
                    'detected_endpoints': endpoints,
                })
            except Exception as e:
                unmapped.append({
                    'file': fname,
                    'path': str(f),
                    'service': service,
                    'method': 'UNKNOWN',
                    'detected_endpoints': [],
                    'error': str(e),
                })
    
    print(f"Total API test files: {total_api_files}")
    print(f"Already mapped: {mapped_count}")
    print(f"Unmapped: {len(unmapped)}")
    print(f"Non-API (excluded): {len(non_api_files)}")
    
    print(f"\n{'='*100}")
    print(f"FILES BY SERVICE")
    print(f"{'='*100}")
    for svc in sorted(by_service.keys()):
        files = by_service[svc]
        print(f"\n  {svc}: {len(files)} files")
    
    print(f"\n{'='*100}")
    print(f"UNMAPPED FILES - SUGGESTED _FILE_TO_ENDPOINT ENTRIES")
    print(f"{'='*100}")
    
    # Group unmapped by service
    unmapped_by_service = defaultdict(list)
    for item in unmapped:
        unmapped_by_service[item['service']].append(item)
    
    for svc in sorted(unmapped_by_service.keys()):
        items = unmapped_by_service[svc]
        print(f"\n  # -- {svc} ({len(items)} unmapped) --")
        for item in sorted(items, key=lambda x: x['file']):
            method = item['method']
            eps = item['detected_endpoints']
            if eps:
                # Use first detected endpoint
                ep = eps[0]
                print(f'    "{item["file"]}": "{method} {ep}",')
            else:
                print(f'    # "{item["file"]}": "{method} ???",  # No endpoint detected')
    
    print(f"\n{'='*100}")


if __name__ == "__main__":
    main()
