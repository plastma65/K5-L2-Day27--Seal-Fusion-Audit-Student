# Báo cáo cá nhân — Nguyễn Đức Hạnh

## 1. Thông tin thành viên

- Họ tên: Nguyễn Đức Hạnh
- MSSV: 2A202603344
- Email: (ghi email trường)
- Bí danh & vai trò trong nhóm: P4, Trưởng QC; máy CVAT `sequence_05` (hold-out)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: soát 7 ngưỡng của P1 trên 41 track (`track_health_01..04.csv`). Khớp: `moving_speed_ms` 3,0 (xe đỗ 0,36–0,75 m/s, xe chạy 6,77–13,36 m/s), `yaw_jump_deg` 90 (chỉ seq03 track 2 = 180°), `size_cv` 0,015 (seq01 track 3 = 0,111 bị bắt; seq03 track 4 = 0,0208, track 6 = 0,021 không bị), `v_max_car_ms` 30 (max 13,36 m/s), `no_support_frames` 3 (seq04 track 90 dài 8 frame), `calib_min_frames` 3 (residual max 8,5 px chỉ 1–2 frame). Đề nghị P1 xem lại: `moving_px` 6,0 vì seq03 track 10 có residual 6,6 px, và seq04 track 5 (xe đỗ, l_mean 9,5 m) làm trung vị xe đỗ lệch.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq03 cam05 `moving_only` (P3 mở f3, f11): ĐÚNG – xe đỗ 1, 5 khớp, xe 8 lệch ~4–5 px ở f3 và ~23 px ở f11, xe 10 lệch ~55 px, cam03 cùng frame khớp; lỗi kéo dài quá f9. Ngoài ra tôi kiểm được bằng số (CVAT API + LiDAR, không cần ảnh): seq01 cam03 từ f8 **cả camera lệch ~1,1°** (mọi track 15,8–28,3 px, cam01/05 cùng frame 1,3–6,5 px); seq05 cam01 từ f12 cả camera lệch ~0,75°; seq05 track 3/8 **đổi ID ở f15** và giữ đến f19.
- Một đính chính của chính tôi: tôi từng kết luận seq01 track 3 `size_drift` là **cờ SAI** (nói thân xe LiDAR dài 5,55 m). Phép đo đó của tôi sai vì tôi tính cả đám điểm không nằm trong bề ngang thân xe. Đo lại đúng (chỉ điểm trong dải ngang ±0,95 m, ở f2, f6, f9, f10, f15, f19): thân xe dài **4,32–4,35 m ở mọi frame**, cuboid 5,44 m từ f10 là thừa ~0,55 m mỗi đầu ⇒ cờ **ĐÚNG**, `LBL` f10–19. P1 mở ảnh f2/f6/f15 thấy cùng kết quả.
- 6 lượt mở ảnh trên seq05 (đúng quỹ được giao): f11→f12→f19 cam01 và f12 cam03 cho cờ `calib_step` – f11 không thấy lệch (0,5 px), f12 hộp lệch sang trái so với xe ~12 px, cam03 cùng frame chỉ −1,2 px (đối chứng), f19 vẫn ~18 px ⇒ **Calibration `SNS`**, không phải đồng bộ thời gian. f14 và f15 cam01 cho `implied_speed` – hai track 3 và 8 đổi chỗ ID ở f15 và giữ đến f19, cuboid vẫn ôm khít điểm LiDAR ⇒ **`LBL` ID swap**, tốc độ 95/91 m/s chỉ là hệ quả.
- Một lần đổi ý khi thấy số liệu mới: tôi đề xuất dùng `moving_px` thấp hơn, nhưng khi soát lại thấy residual trung vị mọi camera 1,4–3,3 px (seq01 cam03 f8 bất thường tới 18,7–20,5 px) nên giữ 6,0, chỉ ghi chú hai track ngoại lệ thay vì đòi đổi ngưỡng.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so px trung vị xe đỗ với xe chạy trên cùng camera và cùng frame. Calibration: cả hai nhóm lệch như nhau, bước nhảy từ một frame rồi giữ nguyên (seq01 cam03 f8: xe đỗ trung vị 19,1 px và xe chạy 22,2 px, trước f8 là 1,5 và 3,5 px). Đồng bộ: chỉ xe chạy lệch (seq03 cam05: xe đỗ 2,0 px, xe chạy 13,6 px).

## 3. Bằng chứng

- `ket-qua/qc6.csv` (15 dòng: 5 sequence × 3 camera, mỗi dòng một camera × sequence) và `ket-qua/decision.md`: tôi chủ trì.
- Đã soát: `ket-qua/thresholds.yaml`, `ket-qua/check_report.md`, `ket-qua/flags_01..04.csv`, `ket-qua/track_health_01..04.csv`.
- Lưu ý: seq01 cam03 f8 lệch lớn hơn các camera khác (15,8–28,3 px so với 1,3–6,5 px), tương đương ~1°, vượt mức 0,5° ~ 9 px.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi đồng bộ thời gian giữa camera và LiDAR (xe đỗ gần như đứng yên nên sai lệch thời gian không lộ, xe chạy thì lệch tỉ lệ với tốc độ). Mã `SNS`, hoặc `PRC` nếu do pipeline xử lý timestamp.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để hold-out là kiểm tra độc lập: nếu chỉnh ngưỡng sau khi thấy seq05 thì ngưỡng đã "ăn" theo dữ liệu kiểm tra và không còn đo được tổng quát hóa. Ngưỡng phải cố định (tag `lock-d27`) và seq05 chạy đúng một lần.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: (a) ID swap, track_id nhảy sang xe khác; (b) timestamp thiếu frame làm `dt` quá nhỏ. Mở đúng hai frame k và k+1 của track đó: nếu cuboid frame k+1 nằm trên xe khác (hoặc hai track đổi cho nhau cùng cặp frame) thì là ID swap, nếu vẫn cùng xe thì kiểm timestamp.
