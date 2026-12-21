"""Validate a CVAT YOLO zip and produce a reproducible 80/20 split.

No archive paths are extracted; only validated image/label pairs are copied.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import random
import zipfile
from pathlib import Path

from PIL import Image


def prepare_dataset(
    archive: str | Path, destination: str | Path, seed: int = 42
) -> dict:
    destination = Path(destination).resolve()
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f"Destination must be empty: {destination}")
    pairs = {}
    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate archive entries")
        if source.read("obj.names").decode().split() != ["stamp"]:
            raise ValueError("Expected one class: stamp")
        hashes = set()
        for name in sorted(names):
            path = Path(name)
            if path.parent.as_posix() != "images" or path.suffix.lower() not in {
                ".jpg",
                ".jpeg",
                ".png",
            }:
                continue
            label_name = f"labels/{path.stem}.txt"
            if label_name not in names or path.stem in pairs:
                raise ValueError(f"Missing label or duplicate stem: {name}")
            raw = source.read(name)
            digest = hashlib.sha256(raw).hexdigest()
            if digest in hashes:
                raise ValueError(f"Duplicate image: {name}")
            hashes.add(digest)
            with Image.open(io.BytesIO(raw)) as image:
                image.verify()
            label = source.read(label_name).decode("utf-8-sig")
            boxes = 0
            for line in label.splitlines():
                if not line.strip():
                    continue
                fields = line.split()
                if len(fields) != 5 or fields[0] != "0":
                    raise ValueError(f"Invalid class/box: {label_name}")
                x, y, w, h = map(float, fields[1:])
                if not all(math.isfinite(v) for v in (x, y, w, h)) or not (
                    0 < w <= 1 and 0 < h <= 1
                ):
                    raise ValueError(f"Invalid dimensions: {label_name}")
                if (
                    min(x - w / 2, y - h / 2) < -0.001
                    or max(x + w / 2, y + h / 2) > 1.001
                ):
                    raise ValueError(f"Box outside image: {label_name}")
                boxes += 1
            pairs[path.stem] = (name, label_name, raw, label, boxes, digest)
        orphan_labels = {
            Path(n).stem
            for n in names
            if n.startswith("labels/") and n.endswith(".txt")
        } - pairs.keys()
        if orphan_labels or len(pairs) < 2:
            raise ValueError(
                f"Orphan labels or insufficient data: {sorted(orphan_labels)}"
            )
        # Stratify by source prefix; validation photos remain independent files.
        groups = {}
        for stem in pairs:
            groups.setdefault(stem.split("_")[0], []).append(stem)
        rng = random.Random(seed)
        validation = set()
        for stems in groups.values():
            rng.shuffle(stems)
            validation.update(
                stems[: max(1, round(len(stems) * 0.2))] if len(stems) > 1 else []
            )
        if not validation:
            validation.add(sorted(pairs)[0])
        manifest = {
            "seed": seed,
            "archive_sha256": hashlib.sha256(Path(archive).read_bytes()).hexdigest(),
            "class": "stamp",
            "images": len(pairs),
            "boxes": sum(p[4] for p in pairs.values()),
            "splits": {},
        }
        for split in ("train", "val"):
            (destination / "images" / split).mkdir(parents=True, exist_ok=True)
            (destination / "labels" / split).mkdir(parents=True, exist_ok=True)
            selected = sorted(
                stem for stem in pairs if (stem in validation) == (split == "val")
            )
            manifest["splits"][split] = []
            for stem in selected:
                name, _, raw, label, boxes, digest = pairs[stem]
                (destination / "images" / split / Path(name).name).write_bytes(raw)
                (destination / "labels" / split / f"{stem}.txt").write_text(label)
                manifest["splits"][split].append(
                    {"image": Path(name).name, "boxes": boxes, "sha256": digest}
                )
    (destination / "data.yaml").write_text(
        f"path: {json.dumps(str(destination))}\ntrain: images/train\nval: images/val\nnames:\n  0: stamp\n"
    )
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("destination")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    manifest = prepare_dataset(args.archive, args.destination, args.seed)
    print(
        json.dumps(
            {**manifest, "splits": {k: len(v) for k, v in manifest["splits"].items()}},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
