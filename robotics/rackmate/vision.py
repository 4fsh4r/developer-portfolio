"""Optional YOLO adapter for a custom-trained IT-component detector.

No weights are bundled: generic pretrained object detectors should not be
assumed to recognise RAM, CPUs, SSDs or network cards reliably.
"""
import os
from pathlib import Path

SUPPORTED = {"ram", "ssd", "cpu", "network_card", "cable", "other"}


def detect_components(image_path: str, model_path: str | None = None) -> list[dict]:
    weights = model_path or os.getenv("RACKMATE_YOLO_MODEL", "")
    if not weights or not Path(weights).is_file():
        raise RuntimeError(
            "Custom detector weights not found. Set RACKMATE_YOLO_MODEL to a "
            "YOLO model trained on IT hardware classes, or use manual intake."
        )
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Install optional dependency: pip install ultralytics") from exc
    model = YOLO(weights)
    results = model.predict(source=image_path, conf=0.35, verbose=False)
    detections = []
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls.item())
            label = str(result.names[class_id]).strip().lower().replace(" ", "_")
            detections.append({
                "label": label,
                "category": label if label in SUPPORTED else "other",
                "confidence": round(float(box.conf.item()), 4),
                "bbox_xyxy": [round(float(v), 2) for v in box.xyxy[0].tolist()],
                "requires_human_confirmation": True,
            })
    return detections
