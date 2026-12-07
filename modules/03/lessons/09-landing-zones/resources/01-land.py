Data Engineering with Python, dbt and Airflow — Lesson 9: Landing zones
Resource: land.py
Purpose: Copy one already-extracted payload into a non-replacing landing receipt and record its provenance.

import argparse
import hashlib
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path


def component(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", value):
        raise argparse.ArgumentTypeError("Use one simple path component")
    return value


def main():
    parser = argparse.ArgumentParser(description="Preserve one extracted payload")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--source", required=True, type=component)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--batch-id", required=True, type=component)
    parser.add_argument("--arrival-id", required=True, type=component)
    parser.add_argument("--name", required=True, type=component)
    parser.add_argument("--root", type=Path, default=Path("landing"))
    args = parser.parse_args()

    if args.name == "manifest.json":
        parser.error("The payload name is reserved for the manifest")
    if not args.input.is_file():
        parser.error("Input must be an existing file")

    directory = args.root / args.source / args.batch_id / args.arrival_id
    directory.mkdir(parents=True, exist_ok=True)
    payload = directory / args.name
    manifest = directory / "manifest.json"
    if payload.exists() or manifest.exists():
        raise SystemExit(f"Arrival already present: {directory}")

    token = uuid.uuid4().hex
    staged_payload = directory / f".{token}.payload.partial"
    staged_manifest = directory / f".{token}.manifest.partial"
    digest = hashlib.sha256()
    byte_count = 0

    try:
        with args.input.open("rb") as source_file, staged_payload.open("xb") as output:
            while chunk := source_file.read(1024 * 1024):
                output.write(chunk)
                digest.update(chunk)
                byte_count += len(chunk)
            output.flush()
            os.fsync(output.fileno())

        record = {
            "source": args.source,
            "origin": args.origin,
            "batch_id": args.batch_id,
            "arrival_id": args.arrival_id,
            "artifact": args.name,
            "source_input": str(args.input),
            "landed_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "byte_count": byte_count,
            "sha256": digest.hexdigest(),
        }
        with staged_manifest.open("x", encoding="utf-8") as output:
            json.dump(record, output, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())

        # These links create final names without replacing existing files.
        # The manifest is published last and marks a completed receipt.
        os.link(staged_payload, payload)
        os.link(staged_manifest, manifest)
    finally:
        staged_payload.unlink(missing_ok=True)
        staged_manifest.unlink(missing_ok=True)

    print(f"Preserved: {payload}")
    print(f"Provenance: {manifest}")
    print(f"SHA-256: {digest.hexdigest()}")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-11-04