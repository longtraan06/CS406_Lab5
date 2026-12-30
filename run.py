"""Train, evaluate, and predict using a custom two-class YOLO detector."""
import argparse
from pathlib import Path
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['train', 'test', 'predict'])
    parser.add_argument('--weights', default=None)
    parser.add_argument('--source', help='Ảnh hoặc thư mục ảnh mới, dùng cho predict')
    parser.add_argument('--epochs', type=int, default=50)
    parser.add_argument('--imgsz', type=int, default=640)
    parser.add_argument('--batch', type=int, default=8)
    parser.add_argument('--device', default='cpu')
    args = parser.parse_args()
    data = ROOT / 'data' / 'dataset.yaml'
    if not data.is_file():
        parser.error('Hãy chạy python prepare.py trước')
    weights = args.weights or ('yolov8n.pt' if args.action == 'train' else str(ROOT / 'results/best.pt'))
    if args.action != 'train' and not Path(weights).is_file():
        parser.error(f'Không tìm thấy trọng số: {weights}')
    model = YOLO(weights)
    common = dict(project=str(ROOT / 'results'), exist_ok=False, device=args.device)
    if args.action == 'train':
        model.train(data=str(data), epochs=args.epochs, imgsz=args.imgsz, batch=args.batch, seed=42, workers=0, name='train', **common)
    elif args.action == 'test':
        model.val(data=str(data), split='test', imgsz=args.imgsz, batch=args.batch, workers=0, name='test', **common)
    else:
        if not args.source or not Path(args.source).exists():
            parser.error('predict cần --source trỏ tới ảnh hoặc thư mục ảnh tồn tại')
        model.predict(source=args.source, imgsz=args.imgsz, conf=0.25, save=True, save_txt=True, save_conf=True, name='predict', **common)


if __name__ == '__main__':
    main()
