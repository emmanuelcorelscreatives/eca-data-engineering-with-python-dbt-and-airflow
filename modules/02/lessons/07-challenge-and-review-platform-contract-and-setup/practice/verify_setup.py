from pathlib import Path
import subprocess
import sys

lines = Path('.env').read_text(encoding='utf-8').splitlines()
settings = dict(
    line.split('=', 1)
    for line in lines
    if line and not line.lstrip().startswith('#') and '=' in line
)
if 'RETAIL_DROP_DIR' not in settings:
    print('error=RETAIL_DROP_DIR is missing from .env')
    sys.exit(1)

drop = Path(settings['RETAIL_DROP_DIR'].strip()) / 'orders_2026-10-31.csv'
print(f'configured_drop={drop}')
print(f'drop_present={drop.is_file()}')
if not drop.is_file():
    sys.exit(1)

command = [
    'docker', 'compose', 'exec', '-T', 'db',
    'psql', '-U', 'retail', '-d', 'retail',
    '-X', '-A', '-t', '-v', 'ON_ERROR_STOP=1',
    '-c', 'SELECT current_database(), current_user, 1;'
]
result = subprocess.run(command, capture_output=True, text=True)
if result.returncode != 0:
    print(f'warehouse_error={result.stderr.strip()}')
    sys.exit(1)
print(f'warehouse_result={result.stdout.strip()}')
if result.stdout.strip() != 'retail|retail|1':
    sys.exit(1)
print('setup_verified=true')
