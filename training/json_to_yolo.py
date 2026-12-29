"""Convert the LabelMe annotations of one bag to YOLO label files."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

if len(sys.argv) != 2:
    raise SystemExit('Usage: python json_to_yolo.py <bag_name>')

bag = sys.argv[1]
src = ROOT / 'data' / 'images_raw' / bag
dst = ROOT / 'data' / 'labels' / bag
if not src.is_dir():
    raise SystemExit(f'Folder not found: {src}')
dst.mkdir(parents=True, exist_ok=True)

lines = (ROOT / 'classes.txt').read_text().splitlines()
classes = [line.strip() for line in lines if line.strip()]

for json_file in sorted(src.glob('*.json')):
    data = json.loads(json_file.read_text())
    w, h = data['imageWidth'], data['imageHeight']

    rows = []
    for shape in data['shapes']:
        label = shape['label'].strip()
        if label not in classes:
            print('Unknown label:', repr(label), 'in', json_file.name)
            continue
        xs = [p[0] for p in shape['points']]
        ys = [p[1] for p in shape['points']]
        # clip the box to the image
        x1, x2 = max(0, min(xs)), min(w, max(xs))
        y1, y2 = max(0, min(ys)), min(h, max(ys))
        # YOLO format: class, centre x, centre y, width, height (all 0..1)
        rows.append(
            f'{classes.index(label)} '
            f'{(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} '
            f'{(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}'
        )

    (dst / f'{json_file.stem}.txt').write_text('\n'.join(rows))

print('Done:', dst)
