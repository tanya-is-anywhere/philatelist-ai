"""Reproducible YOLOv8 training CLI; run from backend with python -m app.ai.train."""

import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--project", default="runs/stamps")
    parser.add_argument("--name", default="yolov8n")
    args = parser.parse_args()
    from ultralytics import YOLO

    model = YOLO(args.model)
    model.train(
        data=str(Path(args.data).resolve()),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        project=str(Path(args.project).resolve()),
        name=args.name,
        seed=42,
        deterministic=True,
        patience=20,
        cache=False,
        plots=True,
    )
    best = Path(model.trainer.best)
    target = Path(__file__).parent / "weights" / "yolov8_stamps.pt"
    target.parent.mkdir(exist_ok=True)
    shutil.copy2(best, target)
    print(f"Best weights: {target}")


if __name__ == "__main__":
    main()
