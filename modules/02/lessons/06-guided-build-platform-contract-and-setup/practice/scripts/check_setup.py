import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
settings = json.loads((ROOT / "config/platform.json").read_text(encoding="utf-8"))
lines = []
passed = True


def record(name, expected, observed, ok):
    global passed
    passed = passed and ok
    lines.append(
        f"{name}: {'PASS' if ok else 'FAIL'}; expected={expected}; observed={observed}"
    )


def compose(*args):
    try:
        result = subprocess.run(
            ["docker", "compose", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        output = result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
        return result.returncode, output
    except (OSError, subprocess.TimeoutExpired) as error:
        return 1, str(error)


sample = ROOT / settings["sample_file"]
record("sample path", settings["sample_file"],
       settings["sample_file"] if sample.is_file() else "missing", sample.is_file())

try:
    with sample.open(newline="", encoding="utf-8") as source:
        actual_header = next(csv.reader(source), [])
    header_observed = ",".join(actual_header)
    header_ok = actual_header == settings["expected_header"]
except (OSError, UnicodeError, csv.Error) as error:
    header_observed = f"read error: {error}"
    header_ok = False
record("CSV header", ",".join(settings["expected_header"]),
       header_observed, header_ok)

status, output = compose("ps", "--status", "running", "--services")
running = set(output.splitlines()) if status == 0 else set()
record("Compose services", "airflow,db",
       ",".join(sorted(running)) if status == 0 else f"command error: {output}",
       status == 0 and {"airflow", "db"}.issubset(running))

status, output = compose(
    "exec", "-T", "db", "psql", "-U", "retail", "-d", "retail",
    "-At", "-c", "SELECT current_database(), current_user();"
)
record("warehouse identity", settings["warehouse_identity"],
       output if status == 0 else f"command error: {output}",
       status == 0 and output == settings["warehouse_identity"])

report = ROOT / "reports/setup-check.txt"
report.parent.mkdir(parents=True, exist_ok=True)
report.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
print(f"Report: {report.relative_to(ROOT)}")
sys.exit(0 if passed else 1)
