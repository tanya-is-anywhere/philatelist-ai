"""Draw the pixel xyxy boxes returned by app.ai.detector."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def read_image(path):
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Cannot decode {path}")
    return image


def draw_frames(image, detections, output):
    canvas = image.copy()
    h, w = canvas.shape[:2]
    thickness = max(1, round(min(w, h) / 400))
    for item in detections:
        x1, y1, x2, y2 = map(round, item["bbox"])
        cv2.rectangle(canvas, (x1, y1), (min(w-1, x2), min(h-1, y2)),
                      (40, 220, 40), thickness)
        cv2.putText(canvas, f"{item['confidence']:.2f}", (x1, max(12, y1-3)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35 * thickness,
                    (40, 220, 40), thickness, cv2.LINE_AA)
    output = Path(output)
    output.parent.mkdir(exist_ok=True, parents=True)
    ok, encoded = cv2.imencode(output.suffix, canvas)
    if not ok:
        raise OSError(output)
    encoded.tofile(output)


if __name__ == "__main__":
    from app.ai.detector import _get_model, detect_stamps

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("output")
    args = parser.parse_args()
    if _get_model() is None:
        parser.error("Configure YOLO_WEIGHTS and install ultralytics")
    draw_frames(read_image(args.image), detect_stamps(args.image), args.output)
