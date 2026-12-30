# BÁO CÁO THỰC HÀNH CS406

## PHÁT HIỆN TÌNH TRẠNG ĐEO KHẨU TRANG TRONG ẢNH

**Sinh viên:** Trần Ngọc Long  
**MSSV:** 24521015  
**Môn học:** CS406 - Xử lý ảnh và ứng dụng

## 1. Giới thiệu bài toán

Phát hiện tình trạng đeo khẩu trang là bài toán định vị đồng thời phân loại từng khuôn mặt trong ảnh. Với một ảnh có thể chứa nhiều người, đầu ra cần có các hộp bao quanh khuôn mặt, nhãn tương ứng và độ tin cậy. Khác với phân loại toàn ảnh, phương pháp phát hiện phải xác định được cả vị trí lẫn loại của nhiều đối tượng.

Bài thực hành xét hai lớp: **with_mask** là khuôn mặt được gán nhãn đeo khẩu trang đúng; **without_mask** là khuôn mặt không đeo khẩu trang. Mục tiêu là xây dựng một quy trình có thể tái lập từ nhãn gốc tới mô hình, đo chất lượng trên tập kiểm thử giữ riêng, và quan sát dự đoán trên ảnh mô hình chưa học. Kết quả chỉ mang tính thử nghiệm học thuật; hai lớp này không mô tả đầy đủ mọi cách đeo khẩu trang.

Khó khăn chính gồm khuôn mặt nhỏ trong ảnh đông người, góc nhìn nghiêng, vùng mặt bị che khuất, ánh sáng thay đổi và số lượng mẫu hai lớp không cân bằng. Một hộp đúng lớp nhưng lệch khỏi khuôn mặt cũng không phải dự đoán định vị tốt. Vì vậy cần xem cả ảnh dự đoán và các chỉ số phát hiện, không chỉ đếm số nhãn đúng.

## 2. Dữ liệu và tiền xử lý

Dữ liệu đầu vào được cung cấp trong thư mục `MaskFaceDataset`: 853 ảnh PNG và 853 tệp Pascal VOC XML tương ứng. Tổng số nhãn gốc là 3.232 `with_mask`, 717 `without_mask` và 123 `mask_weared_incorrect`. Nguồn xuất bản và giấy phép không đi kèm thư mục được cung cấp nên không tự khẳng định xuất xứ hay quyền sử dụng của bộ dữ liệu.

Do đề yêu cầu hai lớp nhưng lớp đeo sai vẫn là một đối tượng thực, toàn bộ 97 ảnh có chứa nhãn `mask_weared_incorrect` bị loại khỏi thí nghiệm. Cách này tránh việc giữ lại khuôn mặt không được gán nhãn và vô tình dạy mô hình coi nó là nền. Đổi lại, mô hình không được đánh giá hay huấn luyện cho trường hợp đeo sai; kết quả trên tình huống này không xác định.

## 3. Chuẩn bị dữ liệu và chia tập

Trong 756 ảnh còn lại, dữ liệu được xáo trộn với seed 42 và chia theo ảnh: 529 ảnh train, 113 ảnh validation và 114 ảnh test, tương ứng xấp xỉ 70% / 15% / 15%. Các hộp từ XML được đổi sang định dạng YOLO gồm mã lớp, tâm hộp, chiều rộng và chiều cao, tất cả tọa độ được chuẩn hóa theo kích thước ảnh. Các hộp vượt biên được cắt vào mép ảnh; 10 hộp được điều chỉnh như vậy, và hộp không hợp lệ sau khi cắt sẽ gây lỗi thay vì bị bỏ qua âm thầm.

| Tập | Số ảnh | with_mask | without_mask |
|---|---:|---:|---:|
| Train | 529 | 1.937 | 339 |
| Validation | 113 | 345 | 78 |
| Test | 114 | 326 | 143 |

Số đối tượng đeo khẩu trang đúng lớn hơn đáng kể, đặc biệt trong tập train. Điều này có thể làm giảm khả năng tổng quát hóa cho lớp ít mẫu. Tập test chỉ được dùng sau khi chọn trọng số từ validation. Chia ngẫu nhiên theo ảnh không bảo đảm các ảnh có cùng người hoặc cùng bối cảnh nằm trong một tập; do đó có nguy cơ tương đồng giữa các tập và kết quả có thể lạc quan hơn khi dùng ảnh thực tế độc lập.

## 4. Kiến trúc mô hình

Thí nghiệm dùng **YOLOv8n**, phiên bản nhỏ của họ YOLO, khởi tạo từ trọng số `yolov8n.pt` được huấn luyện trước. Mô hình trích xuất đặc trưng ảnh qua các khối tích chập và C2f, kết hợp đặc trưng ở nhiều tỷ lệ, rồi dùng đầu phát hiện để dự đoán vị trí hộp và điểm cho hai lớp. Đầu nhiều tỷ lệ giúp xử lý các kích thước đối tượng khác nhau, tuy nhiên việc giảm kích thước ảnh đầu vào vẫn có thể làm mất chi tiết của khuôn mặt nhỏ.

Transfer learning tận dụng biểu diễn thị giác đã học và tinh chỉnh trên dữ liệu khẩu trang. Sau dự đoán, các hộp trùng lặp được lọc, còn những hộp vượt ngưỡng tin cậy được hiển thị. Số điểm tin cậy không nên được hiểu là xác suất đã hiệu chỉnh hoặc bảo đảm dự đoán đúng.

## 5. Quy trình huấn luyện

Các bước gồm: (1) đọc XML, kiểm tra ảnh và chuyển hộp sang định dạng YOLO; (2) chia tập cố định và lưu thống kê; (3) khởi tạo từ trọng số có sẵn; (4) huấn luyện trên tập train và theo dõi validation; (5) chọn `best.pt` theo quy trình của thư viện; (6) đánh giá một lần trên test và dự đoán các ảnh test chưa tham gia huấn luyện. Các tệp mã và lệnh chạy nằm trong `README.md`.

Thí nghiệm thực hiện trên CPU AMD Ryzen 7 8840HS, không có CUDA, Python 3.14.7, PyTorch 2.15.0+cpu và Ultralytics 8.4.266. Kích thước đầu vào là 320, batch 8, seed 42. Đầu tiên chạy 1 epoch từ trọng số gốc; sau đó dùng trọng số tốt nhất của lần đầu để khởi tạo một lần huấn luyện mới 8 epoch. Lần thứ hai khởi tạo lại bộ tối ưu nên không phải tiếp tục nguyên trạng optimizer. Các thông số còn lại do thư viện thiết lập, được lưu trong `results/train/args.yaml` và `results/train-2/args.yaml`.

Đây là thí nghiệm ngắn để kiểm tra toàn bộ quy trình trên CPU, chưa chứng minh mô hình đã hội tụ. README đưa cấu hình 50 epoch và kích thước 640 để người chạy có thể huấn luyện kỹ hơn; đó là đề xuất, không phải cấu hình tạo ra kết quả trong báo cáo này.

## 6. Phương pháp đánh giá

Một dự đoán đúng phải có lớp phù hợp và hộp khớp hộp nhãn với mức giao trên hợp (IoU) đạt ngưỡng. **Precision** là tỷ lệ dự đoán dương đúng trên tổng dự đoán dương; **recall** là tỷ lệ đối tượng thật được phát hiện. Precision thấp cho thấy nhiều báo nhầm, recall thấp cho thấy nhiều đối tượng bị bỏ sót. Ngưỡng dùng cho precision/recall tổng hợp được thư viện xác định theo đường cong F1; ngưỡng hiển thị ảnh dự đoán là 0,25 và không nhất thiết trùng ngưỡng này.

**AP** tổng hợp quan hệ precision-recall khi thay đổi ngưỡng tin cậy. **mAP50** là AP trung bình qua hai lớp tại IoU 0,50; **mAP50-95** là trung bình tại các ngưỡng IoU từ 0,50 đến 0,95, bước 0,05. mAP50-95 khắt khe hơn về vị trí hộp. Giá trị theo từng lớp rất quan trọng vì trung bình chung có thể che khuất chênh lệch giữa lớp nhiều và ít mẫu.

## 7. Kết quả trên tập test

Trọng số `results/best.pt` là bản sao của trọng số tốt nhất từ lần huấn luyện 8 epoch bổ sung. Đánh giá trên 114 ảnh test, gồm 469 hộp nhãn, dùng kích thước 320 và batch 8. Các kết quả do Ultralytics xuất ra được ghi trong `results/test_log.txt` và thư mục `results/test/`.

| Lớp | Số đối tượng | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|---:|
| Trung bình hai lớp | 469 | 0,833 | 0,543 | 0,663 | 0,402 |
| with_mask | 326 | 0,880 | 0,854 | 0,903 | 0,586 |
| without_mask | 143 | 0,787 | 0,232 | 0,422 | 0,218 |

Lớp `without_mask` có recall 0,232, thấp hơn nhiều so với `with_mask` (0,854): ở điểm tổng hợp được báo cáo, phần lớn đối tượng không đeo trong tập này bị bỏ sót. Chênh lệch có thể liên quan mất cân bằng dữ liệu và huấn luyện ngắn, nhưng thí nghiệm chưa đủ để xác định nguyên nhân. mAP50-95 tổng thể thấp hơn mAP50 cho thấy định vị ở các ngưỡng IoU khắt khe còn khó; không thể chỉ dựa vào mAP50 để kết luận hộp chính xác.

![Hình 1. So sánh recall của hai lớp trên tập test.](results/recall_by_class.png)

## 8. Hình minh họa dự đoán

Các hình dưới đây lấy từ tập test giữ riêng, chưa xuất hiện trong quá trình huấn luyện hoặc chọn mô hình. Đây là ảnh mới đối với mô hình, nhưng không phải bộ dữ liệu độc lập bên ngoài. Nhãn cạnh hộp là lớp và độ tin cậy; có thể đối chiếu với XML gốc để xác định dự đoán đúng, nhầm hoặc thiếu. Đánh giá tổng thể cần dựa trên toàn bộ tập test, không chỉ các ảnh được chọn minh họa.

Ở ảnh 103, nhãn gốc có bốn khuôn mặt `with_mask`; mô hình hiển thị bốn hộp cùng lớp. Ở ảnh 124, nhãn gốc có ba `with_mask` và hai `without_mask`; mô hình hiển thị bốn hộp `with_mask` và một `without_mask`, trong đó có một hộp thừa và một khuôn mặt không đeo bị bỏ sót ở mép trái. Hai ví dụ minh họa rõ cả trường hợp phát hiện được và sai sót, không phải mẫu đại diện đủ để suy ra hiệu năng chung.

![Hình 2. Ảnh test 103: bốn dự đoán with_mask.](results/predict/maksssksksss103.jpg)

![Hình 3. Ảnh test 124: dự đoán có một hộp thừa và bỏ sót một khuôn mặt không đeo.](results/predict/maksssksksss124.jpg)

## 9. Nhận xét, hạn chế và cải thiện

Thí nghiệm cho thấy có thể xây dựng quy trình phát hiện hai lớp từ dữ liệu Pascal VOC và đo chất lượng trên tập test giữ riêng. Tuy nhiên, chất lượng thực tế phụ thuộc đáng kể vào số epoch, kích thước đầu vào và mức độ đại diện của dữ liệu. Không suy rộng kết quả từ tập test sang camera, địa điểm, góc nhìn hoặc quần thể khác khi chưa đánh giá riêng.

Hạn chế gồm thời gian huấn luyện ngắn, kích thước đầu vào nhỏ, mất cân bằng lớp, loại ảnh chứa lớp đeo sai và chia ngẫu nhiên theo ảnh thay vì theo người hay bối cảnh. Một số nhãn phải cắt theo biên, còn chất lượng toàn bộ nhãn chưa được kiểm tra thủ công. Mô hình hai lớp cũng không thể kết luận người đeo khẩu trang sai thuộc lớp nào; dùng hệ thống cho mục đích kiểm soát hoặc xử phạt sẽ không phù hợp với bằng chứng hiện có.

Hướng cải thiện: huấn luyện lâu hơn và theo dõi đường cong train/validation; dùng GPU và thử độ phân giải 640; bổ sung, kiểm tra thủ công và cân bằng mẫu không đeo; xây dựng tập test độc lập theo người/bối cảnh; bổ sung lớp đeo sai nếu phạm vi bài toán cho phép; phân tích lỗi theo kích thước mặt, che khuất và ánh sáng. So sánh các cấu hình phải giữ nguyên tập test và chỉ chọn siêu tham số dựa trên validation.

## Tài liệu tham khảo

1. Ultralytics, hướng dẫn định dạng dữ liệu phát hiện: https://docs.ultralytics.com/datasets/detect/
2. Ultralytics, hướng dẫn huấn luyện và đánh giá: https://docs.ultralytics.com/modes/train/ và https://docs.ultralytics.com/modes/val/
3. Ultralytics, hướng dẫn kiểm thử mô hình: https://docs.ultralytics.com/guides/model-testing/
4. Bộ ảnh và nhãn `MaskFaceDataset` do đề bài cung cấp trong workspace; không có tệp mô tả nguồn hoặc giấy phép đi kèm.
