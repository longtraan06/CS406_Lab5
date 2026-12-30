# CS406 — Phát hiện tình trạng đeo khẩu trang

**Sinh viên:** Trần Ngọc Long — **MSSV:** 24521015  
**Môn học:** CS406 — Xử lý ảnh và ứng dụng

Phát hiện khuôn mặt và dự đoán `with_mask` (đeo đúng) hoặc `without_mask` (không đeo) bằng YOLOv8n. Bộ dữ liệu gốc nằm tại `../MaskFaceDataset/` với hai thư mục `images/` và `annotations/`. Đọc [báo cáo](report.md) để xem kết quả và giới hạn của thí nghiệm.

## Cấu trúc

```text
mask_detection/
├── prepare.py             # Chuyển nhãn VOC, chia dữ liệu
├── run.py                 # Huấn luyện, đánh giá và dự đoán
├── requirements.txt
├── report.md              # Báo cáo thí nghiệm
├── report.pdf             # Báo cáo trình bày sẵn để nộp
├── build_report.py        # Tạo lại PDF từ báo cáo Markdown
├── data/                  # Dữ liệu đã chuyển đổi (tạo khi chạy)
└── results/               # Thống kê, mô hình và kết quả thực nghiệm
```

## Cài đặt và chạy

Chạy từ thư mục `mask_detection` trên PowerShell, dùng Python 3.10 trở lên và kết nối mạng để cài thư viện, tải trọng số ban đầu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python prepare.py
python run.py train --epochs 50 --imgsz 640 --batch 8
python run.py test --imgsz 640
python run.py predict --source "duong-dan-den-anh-hoac-thu-muc"
```

Nếu PowerShell chặn kích hoạt môi trường, dùng `.\.venv\Scripts\python.exe` thay cho `python` mà không cần kích hoạt. Để dùng GPU CUDA đã cấu hình PyTorch phù hợp, thêm `--device 0` vào các lệnh `run.py`; mặc định dùng CPU. Có thể chỉ định `--weights <duong-dan-best.pt>` cho bước test hoặc predict. Lần đầu tạo dữ liệu ghi đường dẫn tuyệt đối vào `data/dataset.yaml`; khi di chuyển dự án, xóa hoặc đổi tên thư mục `data` rồi chạy lại `prepare.py`. Lệnh chuẩn bị từ chối ghi đè dữ liệu hiện có.

Mặc định kết quả nằm trong `results/train`, `results/test`, `results/predict`; các lần chạy tiếp theo được thư viện đánh số thư mục để không ghi đè. Test và predict mặc định dùng `results/best.pt` đi kèm báo cáo. Để đánh giá một lần huấn luyện mới, truyền `--weights` trỏ tới `best.pt` của lần đó. Bước dự đoán lưu ảnh vẽ khung và nhãn dạng văn bản kèm độ tin cậy. Ảnh test được giữ riêng khỏi train/validation; ảnh cá nhân mới không nằm trong bộ dữ liệu có thể dùng ở bước `predict`.

## Dữ liệu và cách chia

Chỉ dùng hai lớp theo đề bài. Ảnh có ít nhất một đối tượng `mask_weared_incorrect` bị loại nguyên ảnh, tránh đối tượng không gán nhãn trở thành nền giả. Hộp vượt mép ảnh được cắt theo biên; hộp không hợp lệ sau cắt gây lỗi. Chia ngẫu nhiên theo ảnh, seed 42, 70%/15%/15%. Thống kê được lưu trong `results/dataset_stats.json`; id `0` là `with_mask`, id `1` là `without_mask`. Cách chia không đảm bảo các ảnh gần giống hay cùng người thuộc cùng một nhóm.

Muốn sửa báo cáo, chỉnh `report.md`, cài thêm `reportlab` rồi chạy `python build_report.py`. Công cụ dựng PDF dùng font Arial tại `C:/Windows/Fonts/` và các hình trong `results/`; cần cập nhật đường dẫn font nếu chạy trên hệ điều hành khác.
