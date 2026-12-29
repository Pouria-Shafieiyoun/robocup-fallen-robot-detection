"""Fine-tune a pretrained YOLOv8n on the two classes fallen and standing."""
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent

model = YOLO('yolov8n.pt')
model.train(
    data=str(ROOT / 'robots.yaml'),
    epochs=150,
    imgsz=640,
    batch=8,
    device='cpu',
    project=str(ROOT / 'runs'),
    name='train',
)
