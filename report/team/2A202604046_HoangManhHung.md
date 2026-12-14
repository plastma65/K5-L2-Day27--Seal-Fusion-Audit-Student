# Báo cáo cá nhân — HoangManhHung-2A202604046

## 1. Thông tin thành viên

- Họ tên: Hoàng Mạnh Hùng
- MSSV: 2A202604046
- Email: GitHub `hung096849`
- Bí danh & vai trò trong nhóm: P5 · Điều phối (giữ giờ, 5 slide `ket-qua/present.pdf`, `report/team/group_report.md`); giữ máy CVAT `sequence_02`

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: không giữ `thresholds.yaml` (P1 chốt). Slide 1 trình bày nguyên 6 ngưỡng và lý do từ tệp đó; ví dụ `moving_speed_ms: 3.0` tách được xe đỗ (0,36–0,75 m/s) khỏi xe chạy (6,77–13,36 m/s), là cơ sở cho bảng xe đỗ / xe chạy ở slide 3.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq02 không có cờ nào, nên mình kiểm chiều ngược lại: "không báo cờ" có đúng không. seq02 / f3 / track 7 (cùng ảnh có xe chạy 8, 9, 10) / cam05: xe đỗ và ba xe chạy 8, 9, 10 đều ôm khít thân xe, không hộp nào tụt ra sau, nên không có dấu hiệu lệch đồng bộ. Việc không báo cờ là **đúng**, khớp số script (cam05 xe đỗ 2,1 px, xe chạy 2,5 px, dưới `moving_px` = 6 px). Track 7 bị track 9 che gần hết nên bằng chứng chính là ba xe còn lại. Kết quả: seq02 Release (dòng 13 `audit_log.csv`, các dòng seq02 trong `qc6.csv`).
- Một lần đổi ý khi thấy số liệu mới: ở lượt seq02 f10 cam05 track 8, ban đầu mình ghi hộp chiếu "nằm trên mặt đường trống", tức là nghi hộp lệch khỏi xe. P3 đối chiếu số liệu: ở f10 xe 8 chạy song song sát xe thu dữ liệu (x ≈ 4 m, ngang camera), cuboid vắt qua mặt phẳng camera nên CVAT chiếu bị vỡ; script đo cam05 xe đỗ 2,1 px, xe chạy 2,5 px. Xem lại thì các mảng màu trong ảnh là thân xe giả lập, không phải màu tô của hộp. Mình rút lại nhận định, sửa `finding` dòng 10 thành "không kết luận được", rồi mở thay lượt f3 cam05 (xe nằm trọn khung) để chốt.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so độ lệch hình chiếu của xe đỗ với xe chạy trên cùng camera, cùng đoạn frame. Lệch như nhau ở cả hai nhóm và giữ từ một frame trở đi là calibration; xe đỗ khớp (dưới `moving_px` = 6 px) còn xe chạy lệch tăng theo tốc độ là đồng bộ.

## 3. Bằng chứng

- `scripts/build_present.py`: dựng `ket-qua/present.pdf` (5 slide theo `ngay-27/lab-27.md`: ngưỡng, cờ đúng/sai, calibration hay đồng bộ, sequence 05, quyết định) và vùng số liệu mục 2–4 của `report/team/group_report.md`, đọc trực tiếp `thresholds.yaml`, `flags_0N.csv`, `audit_log.csv`, `check_report.md`, `flags_holdout.csv`, `qc6.csv`, `decision.md`. Slide chỉ có bảng và số, không ảnh dữ liệu.
- `report/team/group_report.md`: mục 1 và 5 viết tay; mục 2–4 sinh từ hồ sơ.
- Lượt mở ảnh `sequence_02` trong `ket-qua/audit_log.csv` (reviewer `P5`), 3 lượt, track 7 dùng 2/3, seq02 dùng 3/10:
  - dòng 9: f10 / track 7 / cam01: xe chạy nhanh nhất (13,1 m/s) khớp, xe đỗ cùng ảnh khớp → sạch.
  - dòng 10: f10 / track 8 / cam05: hình chiếu CVAT bị vỡ (cuboid vắt qua mặt phẳng camera), không kết luận được.
  - dòng 13: f3 / track 7 / cam05: xe đỗ và xe chạy 8, 9, 10 khớp → cam05 sạch.
- Ghi chú vệt điểm thưa ~0,7–0,8 m sau đuôi track 7 (top view f3, f10) do mình nêu, P1 đã đưa vào `GUIDELINE.md` mục Ca đã chốt 1. Ở 13,1 m/s, xe đi khoảng 1,3 m trong một vòng quét LiDAR 0,1 s, nên vệt nhòe dài cỡ đó là hợp lý.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Ở đồng bộ thời gian giữa ảnh camera và LiDAR/nhãn, không phải calibration. Nếu calibration sai thì mọi hộp dời như nhau, xe đỗ cũng lệch; ở đây xe đỗ khớp nên tham số camera đúng. Xe chạy lệch vì nó đã đi thêm v·Δt trong khoảng lệch giờ, nên độ lệch tăng theo tốc độ. Mã nguyên nhân `SNS` (cảm biến kích hoạt lệch giờ), hoặc `PRC` nếu lệch do khâu gắn timestamp khi xử lý. Để chắc, xem thêm một xe chạy nhanh hơn trên cùng camera: lệch phải lớn hơn 10 px. 10 px cũng vượt `moving_px` = 6 px của nhóm, nên luật `moving_only` sẽ bắt.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Sequence 05 là bài kiểm tra độc lập: nó chỉ đo được bộ ngưỡng có dùng được trên lô mới hay không khi ngưỡng chọn trước lúc thấy nó. Nếu chỉnh ngưỡng sau khi xem cờ seq05 thì ngưỡng đã "học" luôn seq05, số cờ đúng/sai trên đó không còn nói gì về lô sau. Tag `lock-d27` ghi lại đúng commit ngưỡng, để coach chấm hold-out trên ngưỡng đó và nhóm không thể sửa lại cho đẹp.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: 80 m/s ở 10 Hz là tâm cuboid nhảy khoảng 8 m giữa hai frame liền nhau, gần gấp 6 lần xe nhanh nhất nhóm đo (13,4 m/s). Nguyên nhân (a): ID nhảy, `track_id` bị gán sang một xe khác cách đó khoảng 8 m; dấu hiệu là một track khác cũng bật cờ ở cùng cặp frame. Nguyên nhân (b): cuboid của chính xe đó bị đặt sai chỗ ở một frame (hộp lệch khỏi đám điểm), rồi quay về. Lượt mở ảnh: mở frame k+1 (frame sau cú nhảy) trên camera thấy xe đó. Nếu hộp mang `track_id` này ôm khít một xe thật nhưng là xe khác so với frame k thì là ID nhảy; nếu hộp không ôm xe nào hoặc lệch khỏi điểm LiDAR thì là cuboid đặt sai. Cả hai đều là `LBL`.
