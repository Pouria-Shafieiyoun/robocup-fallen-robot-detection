"""Merge the split bags into the folder layout that YOLO expects."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'data' / 'split'
LABELS = ROOT / 'data' / 'labels'
TARGET = ROOT / 'data' / 'dataset'

for bag_dir in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
    bag = bag_dir.name
    for part in ['train', 'val', 'test']:
        image_dir = TARGET / 'images' / part
        label_dir = TARGET / 'labels' / part
        image_dir.mkdir(parents=True, exist_ok=True)
        label_dir.mkdir(parents=True, exist_ok=True)
        for image in sorted((bag_dir / part).glob('*.png')):
            # bag name as prefix keeps the file names unique
            name = f'{bag}_{image.stem}'
            shutil.copy2(image, image_dir / f'{name}.png')
            shutil.copy2(LABELS / bag / f'{image.stem}.txt', label_dir / f'{name}.txt')

print('Done:', TARGET)
