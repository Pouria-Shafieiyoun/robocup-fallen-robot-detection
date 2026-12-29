"""Split the labelled images of every bag into train, val and test."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / 'data' / 'images_raw'
LABELS = ROOT / 'data' / 'labels'
OUTPUT = ROOT / 'data' / 'split'

TRAIN_RATIO = 0.7
VAL_RATIO = 0.15

for bag_dir in sorted(p for p in IMAGES.iterdir() if p.is_dir()):
    bag = bag_dir.name

    # only images that have a label file
    images = sorted(
        p for p in bag_dir.glob('*.png')
        if (LABELS / bag / f'{p.stem}.txt').exists()
    )

    # split in recording order: neighbouring frames are almost identical
    n = len(images)
    i_train = int(n * TRAIN_RATIO)
    i_val = int(n * (TRAIN_RATIO + VAL_RATIO))
    parts = {
        'train': images[:i_train],
        'val': images[i_train:i_val],
        'test': images[i_val:],
    }

    for part, files in parts.items():
        target = OUTPUT / bag / part
        target.mkdir(parents=True, exist_ok=True)
        for image in files:
            shutil.copy2(image, target / image.name)

    print(f'{bag}: total={n} ' + ' '.join(f'{k}={len(v)}' for k, v in parts.items()))
