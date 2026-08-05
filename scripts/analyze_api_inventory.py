"""
Temporary analysis script — identify all documented and automated endpoints,
then compare them to find gaps.
Run: python scripts/analyze_api_inventory.py
"""
import re
import pathlib
import sys

# ============================================================
# 1. PARSE ALL MARKDOWN FILES — extract documented endpoints
# ============================================================

def normalize_path(path: str) -> str:
    """Normalize an endpoint path for comparison."""
    path = path.strip().strip('`"\'')
    if path and not path.startswith('/'):
        path = '/' + path
    # Normalize typed route constraints: {id:guid} -> {id}, {id:int} -> {id}
    path = re.sub(r'\{(\w+):[^}]+\}', r'{\1}', path)
    return path.lower()


def parse_markdown_tables(filepath: str) -> list:
    """Extract (method, normalized_path, ticket, sprint) from markdown table rows."""
    content = pathlib.Path(filepath).read_text(encoding='utf-8', errors='replace')
    endpoints = []
    pattern = re.compile(
        r'\|\s*(GET|POST|PUT|PATCH|DELETE)\s*\|\s*`?([^|`\n]+?)`?\s*\|([^|\n]*)\|([^|\n]*)\|',
        re.IGNORECASE,
    )
    for m in pattern.finditer(content):
        method = m.group(1).upper()
        raw_path = m.group(2).strip()
        ticket_col = m.group(3).strip()
        sprint_col = m.group(4).strip()
        path = normalize_path(raw_path)
        if not path or path in ('/endpoint', '/method', '/endpoints'):
            continue
        ticket_match = re.search(r'PLN-\d+', ticket_col)
        ticket = ticket_match.group(0) if ticket_match else ''
        sprint_match = re.search(r'Sprint\s*(\d+)', sprint_col, re.IGNORECASE)
        sprint = 'Sprint ' + sprint_match.group(1) if sprint_match else ''
        endpoints.append({
            'method': method,
            'path': path,
            'ticket': ticket,
            'sprint': sprint,
            'source': pathlib.Path(filepath).name,
        })
    return endpoints


MD_FILES = [
    'docs/API-Endpoint-Ticket-Mapping 1.md',
    'docs/API-Endpoint-Ticket-Mapping-Sprint8-9.md',
    'docs/API-Endpoint-Ticket-Mapping-Sprint10.md',
]

all_documented: dict = {}
for f in MD_FILES:
    for ep in parse_markdown_tables(f):
        key = ep['method'] + ' ' + ep['path']
        if key not in all_documented:
            all_documented[key] = ep

print('=== DOCUMENTED ENDPOINTS ===')
print(f'Total unique documented: {len(all_documented)}')
for k in sorted(all_documented.keys()):
    ep = all_documented[k]
    print(f"  {k:<70}  sprint={ep['sprint']:<12}  ticket={ep['ticket']}")

# ============================================================
# 2. EXTRACT AUTOMATED ENDPOINTS FROM _FILE_TO_ENDPOINT
#    (the canonical source in coverage_metrics_report.py)
#    + SPRINT_DATA
# ============================================================

# Read coverage_metrics_report.py and extract _FILE_TO_ENDPOINT and SPRINT_DATA
report_src = pathlib.Path('utils/coverage_metrics_report.py').read_text(encoding='utf-8')

# Extract all entries from _FILE_TO_ENDPOINT dict
file_to_ep_pattern = re.compile(
    r'"([^"]+\.py)"\s*:\s*"([^"]+)"',
)
file_to_endpoint: dict = {}
in_file_to_ep = False
for line in report_src.split('\n'):
    if '_FILE_TO_ENDPOINT' in line and '=' in line:
        in_file_to_ep = True
    if in_file_to_ep:
        if line.strip().startswith('}') and not '"' in line:
            in_file_to_ep = False
        m = file_to_ep_pattern.search(line)
        if m:
            file_to_endpoint[m.group(1)] = m.group(2)

# Extract all entries from SPRINT_DATA
sprint_ep_pattern = re.compile(
    r'"method"\s*:\s*"([^"]+)".*?"endpoint"\s*:\s*"([^"]+)".*?"service"\s*:\s*"([^"]+)"',
    re.DOTALL,
)
# Use a simpler line-by-line approach for SPRINT_DATA
sprint_apis: list = []
in_sprint = False
current_method = current_endpoint = current_service = ''
for line in report_src.split('\n'):
    if '"method"' in line:
        mm = re.search(r'"method"\s*:\s*"([^"]+)"', line)
        if mm:
            current_method = mm.group(1)
    if '"endpoint"' in line:
        em = re.search(r'"endpoint"\s*:\s*"([^"]+)"', line)
        if em:
            current_endpoint = em.group(1)
    if '"service"' in line:
        sm = re.search(r'"service"\s*:\s*"([^"]+)"', line)
        if sm:
            current_service = sm.group(1)
    if '"tcs"' in line and current_method and current_endpoint:
        sprint_apis.append({
            'method': current_method,
            'endpoint': current_endpoint,
            'service': current_service,
        })
        current_method = current_endpoint = current_service = ''

# Collect all automated endpoints from _FILE_TO_ENDPOINT values
automated_from_file_map: set = set()
for fname, ep_str in file_to_endpoint.items():
    # ep_str is like "GET /api/settings/order-manager"
    # or "POST /api/device/DeviceAPI (GETDSNAMESLIST)"
    parts = ep_str.split(' ', 1)
    if len(parts) == 2 and parts[0].upper() in {'GET', 'POST', 'PUT', 'PATCH', 'DELETE'}:
        method = parts[0].upper()
        path = normalize_path(parts[1])
        automated_from_file_map.add((method, path, ep_str))

# Collect all automated endpoints from SPRINT_DATA
automated_from_sprint: set = set()
for api in sprint_apis:
    method = api['method'].upper()
    raw_ep = api['endpoint']
    # Strip annotation suffixes like " (old)", " (BulkPro)", " (GETDSNAMESLIST)"
    clean_ep = re.sub(r'\s*\([^)]+\)\s*$', '', raw_ep).strip()
    path = normalize_path(clean_ep)
    automated_from_sprint.add((method, path, raw_ep))

print('\n\n=== AUTOMATED ENDPOINTS (from _FILE_TO_ENDPOINT) ===')
print(f'Total: {len(automated_from_file_map)}')
for method, path, raw in sorted(automated_from_file_map):
    print(f'  {method} {path}')

print('\n\n=== AUTOMATED ENDPOINTS (from SPRINT_DATA) ===')
print(f'Total: {len(automated_from_sprint)}')
for method, path, raw in sorted(automated_from_sprint):
    print(f'  {method} {path}  (raw: {raw})')

# ============================================================
# 3. UNION of all automated endpoints
# ============================================================
all_automated: dict = {}
for method, path, raw in automated_from_file_map:
    key = method + ' ' + path
    if key not in all_automated:
        all_automated[key] = {'method': method, 'path': path, 'raw': raw}
for method, path, raw in automated_from_sprint:
    key = method + ' ' + path
    if key not in all_automated:
        all_automated[key] = {'method': method, 'path': path, 'raw': raw}

print('\n\n=== ALL AUTOMATED ENDPOINTS (union) ===')
print(f'Total unique automated: {len(all_automated)}')

# ============================================================
# 4. COMPARE: find automated endpoints NOT in any markdown
# ============================================================
# Build documented keys set (normalized)
documented_keys: set = set()
for k in all_documented:
    parts = k.split(' ', 1)
    documented_keys.add(parts[0].upper() + ' ' + parts[1])

automated_not_in_docs: list = []
automated_in_docs: list = []

for key, info in sorted(all_automated.items()):
    # Try exact match first
    if key in documented_keys:
        automated_in_docs.append(key)
        continue
    # Try fuzzy match: strip annotations from automated path
    method = info['method']
    path = info['path']
    # Check if any documented key matches after stripping (old), etc.
    found = False
    for dk in documented_keys:
        dm, dp = dk.split(' ', 1)
        if dm == method and dp == path:
            found = True
            break
    if found:
        automated_in_docs.append(key)
    else:
        automated_not_in_docs.append({'key': key, 'method': method, 'path': path, 'raw': info['raw']})

print('\n\n=== AUTOMATED BUT NOT IN ANY MARKDOWN ===')
print(f'Count: {len(automated_not_in_docs)}')
for item in sorted(automated_not_in_docs, key=lambda x: x['key']):
    print(f"  {item['key']:<70}  (raw: {item['raw']})")

print('\n\n=== DOCUMENTED BUT NOT YET AUTOMATED ===')
pending: list = []
for dk in sorted(documented_keys):
    if dk not in all_automated:
        pending.append(dk)
print(f'Count: {len(pending)}')
for p in pending:
    ep = all_documented.get(p, {})
    print(f"  {p:<70}  sprint={ep.get('sprint',''):<12}  ticket={ep.get('ticket','')}")

print('\n\n=== SUMMARY ===')
total_documented = len(all_documented)
total_automated = len(all_automated)
automated_matching_docs = len(automated_in_docs)
undocumented_automated = len(automated_not_in_docs)
overall_inventory = len(set(list(all_documented.keys()) + list(all_automated.keys())))
pending_count = len(pending)
overall_cov = round(total_automated / overall_inventory * 100, 1) if overall_inventory else 0
doc_cov = round(automated_matching_docs / total_documented * 100, 1) if total_documented else 0

print(f'  Documented Delivered APIs          : {total_documented}')
print(f'  Automated APIs (total)             : {total_automated}')
print(f'  Automated matching Markdown        : {automated_matching_docs}')
print(f'  Automated NOT in Markdown          : {undocumented_automated}')
print(f'  Overall Unique API Inventory       : {overall_inventory}')
print(f'  Pending (documented, not automated): {pending_count}')
print(f'  Overall Automation Coverage        : {overall_cov}%')
print(f'  Documented Automation Coverage     : {doc_cov}%')
