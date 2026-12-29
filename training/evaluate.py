"""Measure a trained model on the test images and save the predictions."""
import sys
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent

if len(sys.argv) != 2:
    raise SystemExit('Usage: python evaluate.py <path/to/best.pt>')

model = YOLO(sys.argv[1])

# precision, recall and mAP on the test split
model.val(data=str(ROOT / 'robots.yaml'), split='test', device='cpu',
          project=str(ROOT / 'runs'), name='val')

# test images with the predicted boxes drawn in
model.predict(
    source=str(ROOT / 'data' / 'dataset' / 'images' / 'test'),
    conf=0.3,
    iou=0.4,
    save=True,
    device='cpu',
    project=str(ROOT / 'runs'),
    name='predictions',
)
