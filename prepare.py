"""Convert the supplied Pascal VOC dataset into deterministic YOLO splits."""
from collections import Counter
from pathlib import Path
import json
import random
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'MaskFaceDataset'
OUT = ROOT / 'data'
CLASSES = {'with_mask': 0, 'without_mask': 1}


def main():
    files = sorted((SOURCE / 'annotations').glob('*.xml'))
    if not files:
        raise FileNotFoundError(f'Không tìm thấy nhãn trong {SOURCE}')
    counts, kept, excluded, clipped = Counter(), [], 0, 0
    for xml in files:
        root = ET.parse(xml).getroot()
        objects = root.findall('object')
        counts.update(obj.findtext('name') for obj in objects)
        if any(obj.findtext('name') not in CLASSES for obj in objects):
            excluded += 1
            continue
        image = SOURCE / 'images' / root.findtext('filename')
        if not image.is_file():
            raise FileNotFoundError(image)
        w, h = int(root.findtext('size/width')), int(root.findtext('size/height'))
        labels = []
        for obj in objects:
            box = obj.find('bndbox')
            x1, y1, x2, y2 = (float(box.findtext(k)) for k in ('xmin', 'ymin', 'xmax', 'ymax'))
            bounded = (max(0, x1), max(0, y1), min(w, x2), min(h, y2))
            clipped += bounded != (x1, y1, x2, y2)
            x1, y1, x2, y2 = bounded
            if not (0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h):
                raise ValueError(f'Tọa độ không hợp lệ: {xml.name}, {x1, y1, x2, y2}')
            labels.append(f"{CLASSES[obj.findtext('name')]} {(x1+x2)/(2*w):.6f} {(y1+y2)/(2*h):.6f} {(x2-x1)/w:.6f} {(y2-y1)/h:.6f}")
        kept.append((image, labels))
    random.Random(42).shuffle(kept)
    n = len(kept)
    splits = {'train': kept[:int(n*.7)], 'val': kept[int(n*.7):int(n*.85)], 'test': kept[int(n*.85):]}
    if OUT.exists():
        raise FileExistsError(f'{OUT} đã tồn tại; đổi tên hoặc xóa thủ công trước khi chuẩn bị lại')
    for split, items in splits.items():
        for folder in ('images', 'labels'):
            (OUT / folder / split).mkdir(parents=True, exist_ok=True)
        for image, labels in items:
            shutil.copy2(image, OUT / 'images' / split / image.name)
            (OUT / 'labels' / split / f'{image.stem}.txt').write_text('\n'.join(labels) + ('\n' if labels else ''), encoding='utf-8')
    (OUT / 'dataset.yaml').write_text(f"path: '{OUT.as_posix()}'\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: with_mask\n  1: without_mask\n", encoding='utf-8')
    stats = {'source_images': len(files), 'source_objects': counts, 'excluded_images': excluded, 'clipped_boxes': clipped,
             'splits': {k: {'images': len(v), 'objects': dict(Counter(line.split()[0] for _, labels in v for line in labels))} for k, v in splits.items()}}
    (ROOT / 'results').mkdir(exist_ok=True)
    (ROOT / 'results' / 'dataset_stats.json').write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
