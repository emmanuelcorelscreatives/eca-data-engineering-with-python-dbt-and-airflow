import hashlib
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit('Usage: python3 tests/file_sha256.py PATH')

file_path = Path(sys.argv[1])
digest = hashlib.sha256()
with file_path.open('rb') as source:
    for chunk in iter(lambda: source.read(1024 * 1024), b''):
        digest.update(chunk)
print(digest.hexdigest())


