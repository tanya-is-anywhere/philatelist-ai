"""One-class evaluation of detect_stamps on an independent labelled set."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from app.ai.draw_frames import draw_frames, read_image


def iou(a, b):
    width = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    height = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    intersection = width * height
    area_a = (a[2]-a[0]) * (a[3]-a[1])
    area_b = (b[2]-b[0]) * (b[3]-b[1])
    return intersection / (area_a + area_b - intersection)


def match(truth, predictions):
    remaining = set(range(len(truth)))
    pairs = []
    for item in sorted(predictions, key=lambda p: -p["confidence"]):
        if not remaining:
            break
        score, index = max((iou(item["bbox"], truth[k]), k) for k in remaining)
        if score >= 0.5:
            remaining.remove(index)
            pairs.append((index, score))
    return pairs


def check_contract(items, w, h):
    if not isinstance(items, list):
        raise TypeError("Expected a list")
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("bbox"), list):
            raise TypeError(item)
        x, y, r, b = item["bbox"]
        score = item["confidence"]
        if not all(type(v) in (float, int) for v in (x, y, r, b, score)):
            raise TypeError(item)
        if not (0 <= x < r <= w and 0 <= y < b <= h and 0 <= score <= 1):
            raise ValueError(item)


def labels(path, w, h):
    boxes = []
    for line in path.read_text().splitlines():
        c, x, y, a, b = map(float, line.split())
        if c != 0:
            raise ValueError(path)
        boxes.append([(x-a/2)*w, (y-b/2)*h, (x+a/2)*w, (y+b/2)*h])
    if not boxes:
        raise ValueError(path)
    check_contract([dict(bbox=b, confidence=1) for b in boxes], w, h)
    return boxes


def run(root, output):
    from app.ai.detector import _get_model, detect_stamps

    if _get_model() is None:
        raise RuntimeError("YOLO unavailable. Check YOLO_WEIGHTS and ultralytics.")
    with (root / "sources.csv").open(encoding="utf-8-sig") as file:
        sources = list(csv.DictReader(file))
    names = {row["Фото"] for row in sources}
    if len(names) != 20 or len(sources) != 20:
        raise ValueError("Expected 20 distinct photos")
    rows, details = [], {}
    for row in sources:
        name = row["Фото"]
        path = root / "images" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["SHA256"]:
            raise ValueError(path)
        image = read_image(path)
        h, w = image.shape[:2]
        gt = labels(root / "labels" / (path.stem + ".txt"), w, h)
        pred = detect_stamps(str(path.resolve()))
        check_contract(pred, w, h)
        pairs = match(gt, pred)
        tp = len(pairs)
        fn, fp = len(gt)-tp, len(pred)-tp
        rows.append([name, len(gt), tp, fn+fp, fn, fp, row["Группа"]])
        details[name] = dict(truth=gt, predictions=pred, matched_truth_iou=pairs)
        draw_frames(image, pred, output / "frames" / name)
    with (output / "metrics.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Фото","Всего марок","Найдено","Ошибки","FN","FP","Группа"])
        writer.writerows(rows)
    (output / "detections.json").write_text(json.dumps(details, indent=2))
    n, tp, errors, fn, fp = [sum(row[i] for row in rows) for i in range(1,6)]
    print(f"GT={n} TP={tp} FN={fn} FP={fp} miss={fn/n:.2%} "
          f"photos with errors={sum(r[3]>0 for r in rows)/len(rows):.2%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.dataset, args.output)
