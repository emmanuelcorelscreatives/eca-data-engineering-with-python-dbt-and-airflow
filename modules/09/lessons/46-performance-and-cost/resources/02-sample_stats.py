Data Engineering with Python, dbt and Airflow — Lesson 46: Performance and cost
Resource: sample_stats.py
Purpose: Capture repeatable, timestamped Docker CPU, memory, network, and block-I/O snapshots for the running Compose project.

import csv
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

INTERVAL_SECONDS = 2
FIELDS = [
    'sample_id', 'utc_time', 'container', 'cpu_percent',
    'mem_used_mib', 'mem_limit_mib', 'net_io', 'block_io',
]
UNITS = {
    'B': 1, 'kB': 1000, 'MB': 1000**2, 'GB': 1000**3,
    'KiB': 1024, 'MiB': 1024**2, 'GiB': 1024**3,
}


def mib(value):
    match = re.fullmatch(r'\s*([\d.]+)\s*(B|kB|MB|GB|KiB|MiB|GiB)\s*', value)
    if not match:
        return ''
    return round(float(match.group(1)) * UNITS[match.group(2)] / 1024**2, 2)


def command(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def running_containers():
    output = command('docker', 'compose', 'ps', '--format', 'json')
    rows = [json.loads(line) for line in output.splitlines() if line.strip()]
    return [row['ID'] for row in rows if row.get('State') == 'running']


def main():
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    filename = Path(f'stats_{stamp}.csv')
    print(f'Writing {filename}; press Control-C after the Airflow run finishes.', flush=True)
    with filename.open('x', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        sample_id = 0
        try:
            while True:
                ids = running_containers()
                sample_id += 1
                captured_at = datetime.now(timezone.utc).isoformat()
                if ids:
                    data = command('docker', 'stats', '--no-stream', '--format', 'json', *ids)
                    for line in data.splitlines():
                        if not line.strip():
                            continue
                        stat = json.loads(line)
                        memory = stat.get('MemUsage', '').split(' / ')
                        writer.writerow({
                            'sample_id': sample_id,
                            'utc_time': captured_at,
                            'container': stat.get('Name', stat.get('Container', '')),
                            'cpu_percent': stat.get('CPUPerc', ''),
                            'mem_used_mib': mib(memory[0]) if memory else '',
                            'mem_limit_mib': mib(memory[1]) if len(memory) > 1 else '',
                            'net_io': stat.get('NetIO', ''),
                            'block_io': stat.get('BlockIO', ''),
                        })
                    output.flush()
                time.sleep(INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print(f'Stopped. Samples saved in {filename}.', flush=True)


if __name__ == '__main__':
    main()


Verified course plan date: 2026-11-04