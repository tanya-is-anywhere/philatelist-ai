"""Fill vectors from an explicit CSV (stamp_id,image_path), never invent catalogue data.

Usage: python -m app.ai.seed_embeddings manifest.csv [--apply]
Relative image paths are resolved beside the manifest. No remote URLs are fetched.
Without --apply, only validate the manifest and print the proposed changes.
"""

from __future__ import annotations

import argparse
import csv
import json
import uuid
from pathlib import Path

from app.ai.embedder import get_embedding
from app.db.models import Stamp
from app.db.session import SessionLocal
from PIL import Image
from sqlalchemy import select


def read_manifest(path: Path) -> list[tuple[uuid.UUID, Path]]:
    rows = []
    ids = set()
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["stamp_id", "image_path"]:
            raise ValueError("CSV columns must be stamp_id,image_path")
        for row in reader:
            stamp_id = uuid.UUID(row["stamp_id"])
            if stamp_id in ids:
                raise ValueError(f"Duplicate stamp ID: {stamp_id}")
            ids.add(stamp_id)
            image_path = Path(row["image_path"])
            if not image_path.is_absolute():
                image_path = path.resolve().parent / image_path
            with Image.open(image_path) as image:
                image.verify()
            rows.append((stamp_id, image_path))
    return rows


def seed(manifest: Path, *, apply: bool = False) -> dict:
    rows = read_manifest(manifest)
    report = {"rows": len(rows), "written": 0, "already_present": 0, "missing_ids": []}
    with SessionLocal() as db:
        # Validate all identities before writing anything. Preserve existing vectors.
        found = {}
        for stamp_id, _ in rows:
            stamp = db.scalar(select(Stamp).where(Stamp.id == stamp_id))
            if stamp is None:
                report["missing_ids"].append(str(stamp_id))
            else:
                found[stamp_id] = stamp
        if report["missing_ids"]:
            raise ValueError(f"Unknown catalogue IDs: {report['missing_ids']}")
        for stamp_id, image_path in rows:
            stamp = found[stamp_id]
            if stamp.embedding is not None:
                report["already_present"] += 1
                continue
            if apply:
                stamp.embedding = get_embedding(str(image_path))
                report["written"] += 1
        if apply:
            db.commit()  # one transaction; exceptions roll back the entire batch
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    print(json.dumps(seed(args.manifest, apply=args.apply), indent=2))


if __name__ == "__main__":
    main()
