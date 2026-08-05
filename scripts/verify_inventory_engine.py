"""
Verification script for the new API Inventory Engine (Section 3C).
Run: python scripts/verify_inventory_engine.py
"""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, '.')

from utils.coverage_metrics_report import CoverageMetricsReport

# ── 1. Test markdown parser ───────────────────────────────────────────
print('=== Testing collect_documented_inventory() ===')
CoverageMetricsReport.collect_documented_inventory()
doc_inv = CoverageMetricsReport._documented_inventory
print(f'Documented endpoints parsed: {len(doc_inv)}')
# Show a sample
for i, (k, v) in enumerate(sorted(doc_inv.items())[:5]):
    print(f'  {k}  sprint={v["sprint"]}  ticket={v["ticket"]}')
print(f'  ... ({len(doc_inv) - 5} more)')

# ── 2. Test comparator ────────────────────────────────────────────────
print()
print('=== Testing compute_api_inventory_metrics() ===')
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    metrics = CoverageMetricsReport.compute_api_inventory_metrics()
    if w:
        print(f'Warning: {str(w[0].message)}')

doc_count   = metrics['documented_count']
auto_count  = metrics['automated_count']
match_count = metrics['automated_matching_docs']
undoc_count = metrics['undocumented_automated']
overall_inv = metrics['overall_inventory']
pending     = metrics['pending_documented']
overall_cov = metrics['overall_coverage_pct']
doc_cov     = metrics['documented_coverage_pct']

print(f'Documented Delivered APIs          : {doc_count}')
print(f'Automated APIs (total)             : {auto_count}')
print(f'Automated matching Markdown        : {match_count}')
print(f'Automated NOT in Markdown          : {undoc_count}')
print(f'Overall Unique API Inventory       : {overall_inv}')
print(f'Pending (documented, not automated): {pending}')
print(f'Overall Automation Coverage        : {overall_cov}%')
print(f'Documented Automation Coverage     : {doc_cov}%')

print()
print('=== Undocumented Automated APIs ===')
for item in CoverageMetricsReport._undocumented_automated[:10]:
    print(f'  {item["display_key"]}  service={item["service"]}')
if len(CoverageMetricsReport._undocumented_automated) > 10:
    print(f'  ... ({len(CoverageMetricsReport._undocumented_automated) - 10} more)')

# ── 3. Test framework inventory ───────────────────────────────────────
print()
print('=== Testing collect_framework_inventory() ===')
CoverageMetricsReport.collect_framework_inventory()
inv = CoverageMetricsReport._framework_inventory
print(f'Framework inventory: {len(inv)} test functions')

# ── 4. Test report generation ─────────────────────────────────────────
print()
print('=== Testing generate() ===')
Path('reports').mkdir(exist_ok=True)
CoverageMetricsReport.generate('reports/test_inventory_report.html', 'custom')
report_path = Path('reports/test_inventory_report.html')
print(f'Report generated: {report_path.exists()}')
size_kb = report_path.stat().st_size // 1024
print(f'Report size: {size_kb} KB')

# ── 5. Content checks ─────────────────────────────────────────────────
content = report_path.read_text(encoding='utf-8')
checks = [
    ('sec3c' in content,                                         'Section 3C ID present'),
    ('API Inventory Analysis' in content,                        'Section 3C title present'),
    ('Documented Delivered APIs' in content,                     'Documented Delivered APIs KPI'),
    ('Automated APIs (Total)' in content,                        'Automated APIs KPI'),
    ('Automated Not in Mapping' in content,                      'Undocumented APIs KPI'),
    ('Overall Unique API Inventory' in content,                  'Overall Inventory KPI'),
    ('Pending Documented APIs' in content,                       'Pending APIs KPI'),
    ('Overall Automation Coverage' in content,                   'Overall Coverage KPI'),
    ('Documented Coverage' in content,                           'Documented Coverage KPI'),
    ('API Inventory' in content,                                 'Nav link present'),
    ('Automated APIs Not Present in Developer Mapping' in content, 'Undocumented table header'),
    ('How these metrics are calculated' in content,              'Metrics explanation note'),
    ('sec3c-body' in content,                                    'Section 3C body ID present'),
    (f'{doc_count}' in content,                                  'Documented count in report'),
    (f'{auto_count}' in content,                                 'Automated count in report'),
    (f'{overall_cov}%' in content,                               'Overall coverage % in report'),
    (f'{doc_cov}%' in content,                                   'Documented coverage % in report'),
    # Verify existing sections are still present
    ('sec1' in content,                                          'Section 1 still present'),
    ('sec2' in content,                                          'Section 2 still present'),
    ('sec3b' in content,                                         'Section 3B still present'),
    ('sec4' in content,                                          'Section 4 still present'),
    ('sec7' in content,                                          'Section 7 still present'),
    # Verify nav has 9 items
    (content.count('nav-link') >= 9,                             'Nav has >= 9 links'),
]

print()
print('=== Section 3C Content Checks ===')
all_pass = True
for passed, label in checks:
    status = 'PASS' if passed else 'FAIL'
    if not passed:
        all_pass = False
    print(f'  [{status}] {label}')

print()
if all_pass:
    print('ALL CHECKS PASSED')
    print(f'Report available at: reports/test_inventory_report.html')
else:
    print('SOME CHECKS FAILED — review output above')
    sys.exit(1)
