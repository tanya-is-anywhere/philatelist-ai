"""Detect, print boxes and save an annotated image using explicit YOLO weights."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--weights", required=True)
    parser.add_argument("--output", default="output_test.jpg")
    args = parser.parse_args()
    from ultralytics import YOLO

    result = YOLO(args.weights).predict(args.image, device="cpu", verbose=False)[0]
    boxes = [
        {"bbox": box.xyxy[0].tolist(), "confidence": float(box.conf[0])}
        for box in result.boxes
    ]
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    result.save(filename=args.output)
    print(json.dumps({"count": len(boxes), "detections": boxes}, indent=2))


if __name__ == "__main__":
    main()
