# Kết quả kiểm thử

- Dữ liệu: 114 ảnh test, 469 đối tượng; model: `best.pt`, đầu vào 320, batch 8, CPU.
- Trung bình hai lớp: precision **0,833**, recall **0,543**, mAP50 **0,663**, mAP50-95 **0,402**.
- with_mask (326 đối tượng): precision 0,880, recall 0,854, mAP50 0,903, mAP50-95 0,586.
- without_mask (143 đối tượng): precision 0,787, recall 0,232, mAP50 0,422, mAP50-95 0,218.

Nguồn: `test_log.txt`. Dự đoán mẫu và nhãn có độ tin cậy: `predict/`. Độ nhạy với lớp không đeo thấp; đây là kết quả thử nghiệm ngắn, chưa phù hợp để sử dụng thực tế.
