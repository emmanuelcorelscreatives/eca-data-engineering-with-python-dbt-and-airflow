"""Inspect existing generated files only; does not run dbt or open a browser."""
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit('Usage: python check_artifacts.py TARGET_DIRECTORY')
target = Path(sys.argv[1])

def require(ok, message):
    if not ok:
        raise ValueError(message)

manifest = json.loads((target / 'manifest.json').read_text())
catalog = json.loads((target / 'catalog.json').read_text())
require((target / 'index.html').is_file() and (target / 'index.html').stat().st_size > 0,
        'Missing documentation entry point')
nodes = manifest['nodes']
report_id = 'model.retail_lesson23.rpt_daily_sales'
fact_id = 'model.retail_lesson23.fct_order_lines'
report = nodes[report_id]
require(report['depends_on']['nodes'] == [fact_id], 'Wrong report lineage')
# Read the exact authored folded descriptions, not the generated output itself.
authored = (root / 'reference/authored-properties.yml.txt').read_text()
expected = []
lines = authored.splitlines()
for i, line in enumerate(lines):
    if line.strip() != 'description: >':
        continue
    indent = len(line) - len(line.lstrip())
    paragraph = []
    for following in lines[i + 1:]:
        if following.strip() and len(following) - len(following.lstrip()) <= indent:
            break
        paragraph.append(following.strip())
    expected.append(' '.join(' '.join(paragraph).split()))
require(len(expected) == 5, 'Expected model plus four authored descriptions')
require(report['description'].strip() == expected[0], 'Model description differs')
columns = ['order_date', 'currency_code', 'order_line_count', 'net_sales_amount']
for name, description in zip(columns, expected[1:]):
    require(report['columns'][name]['description'].strip() == description, 'Column description differs: ' + name)
require(report['config']['meta'].get('owner') == 'Retail analytics', 'Owner metadata missing')
retained = [n for n in nodes.values() if n['resource_type'] == 'test'
            and n.get('test_metadata', {}).get('name') == 'not_null'
            and n.get('column_name') == 'order_date'
            and report_id in n['depends_on']['nodes']]
require(len(retained) == 1, 'Original not-null assertion was not retained exactly once')
actual_columns = catalog['nodes'][report_id]['columns']
require(set(actual_columns) == set(columns), 'Catalog report columns differ')
results = json.loads((target.parent / 'test-target/run_results.json').read_text())['results']
require(len(results) == 1 and results[0]['unique_id'] == retained[0]['unique_id']
        and results[0]['status'] == 'pass', 'Retained test has not actually passed')
print('Artifact descriptions, ownership, lineage, catalog columns and retained test match.')
print('Generated file inspection only; browser rendering remains separately unverified.')
