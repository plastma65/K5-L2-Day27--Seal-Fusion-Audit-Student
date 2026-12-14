# Báo cáo cá nhân — NguyenTienThinh-2A202603354

## 1. Thông tin thành viên

- Họ tên: Nguyễn Tiến Thịnh
- MSSV: 2A202603354
- Email: GitHub `thinhnguyen83205`
- Bí danh & vai trò trong nhóm: P1 · Trưởng guideline (chốt ngưỡng `ket-qua/thresholds.yaml`, viết `GUIDELINE.md`); giữ máy CVAT `sequence_01`

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ:
  - `moving_speed_ms: 3.0`: xe đỗ 0.36–0.75 m/s, xe chạy 6.77–13.36 m/s, không track nào ở giữa.
  - `size_cv: 0.015`: 38/41 track = 0.0; seq03 track 4 = 0.0208, track 6 = 0.021, seq01 track 3 = 0.111. Mức 0.05 bỏ sót 2 track của seq03.
  - `yaw_jump_deg: 90`: 40/41 track nhảy 0°, seq03 track 2 nhảy 180°.
  - `v_max_car_ms: 30`: xe nhanh nhất 13.4 m/s; ID nhảy giữa 2 xe cách < 5 m sẽ lọt ngưỡng 50.
  - `no_support_frames: 3`: box nghi ma seq04 track 90 kéo dài 8 frame.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq01 / f8 / t4 + t7 / cam03, cờ `calib_step` **đúng**. f7 khung t4 còn khít; f8 cả xe đỗ t4 và xe chạy t7 cùng lệch trái (~1/6 và ~1/4 khung; script 19,0 / 23,6 px), f15 t7 vẫn lệch như f8. Xe đỗ cũng lệch, cùng chiều, cùng cỡ, giữ từ f8 nên là calibration cam03 (SNS), không phải đồng bộ. Thêm: seq01 t3 f2/f6 cuboid 4,35 m khít LiDAR, f15 cuboid 5,44 m thừa ~0,55 m mỗi đầu, không có điểm → `size_drift` đúng, LBL ở f10–19 (bác bỏ giả thuyết 3 frame đầu vẽ ngắn)
- Một lần đổi ý khi thấy số liệu mới: ban đầu coi `size_drift` của seq03 track 4 và track 6 là kích thước trôi. Khi thấy cả hai cùng có cờ `implied_speed` 84 m/s ở f11–12, đối chiếu `labels.json` thì thấy tại f12 hai track đổi chỗ cho nhau (x = 23,0 ↔ 31,5 m) và đổi luôn kích thước (4,42×1,93 ↔ 4,48×1,85). Kết luận đây là ID swap (LBL), `size_drift` chỉ là hệ quả. P3 đã xác nhận bằng ảnh f11/f12 cam01. Ngoài ra đã sửa lý do `size_cv` từ 36/41 thành 38/41 sau khi đếm lại trên `track_health` chính thức.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so xe đỗ với xe chạy trên cùng camera, cùng frame. seq01 cam03 từ f8: xe đỗ t4 lệch 19,0 px (f7 chỉ 1,2 px); ở f15 xe chạy t7 lệch 22,7 px, xe đỗ t4 18,7 px, tức lệch như nhau, và bước nhảy giữ nguyên đến f19, nên là calibration (SNS). seq03 cam05 f0–4: xe đỗ 1,6–3,5 px, xe chạy 14,6–15,5 px, chỉ xe chạy lệch, nên là đồng bộ (SNS/PRC).

## 3. Bằng chứng

- `ket-qua/thresholds.yaml` (toàn bộ ngưỡng và `# lý do:`); `GUIDELINE.md` (guideline kiểm định và mục "Ca đã chốt" #1: vệt LiDAR sau đuôi xe chạy seq02 t7); T1 seq01 frame 0 trong `TEAM.md`; các dòng `audit_log.csv` có `reviewer = P1` ở seq01: 6 lượt seq01 (f7, f8, f15 cam03; f2, f6, f15 cam01).
- Cách kiểm lại gợi ý của AI (theo RULES): AI chỉ dùng trên số liệu và mã nguồn, không đưa ảnh vào. Mọi con số đã đối chiếu lại với `labels.json` / `track_health_0N.csv` (ví dụ phát hiện và sửa "tâm dời 0,05 m" thành 0,08 m, "36/41" thành 38/41), và mọi kết luận về lỗi được xác nhận hoặc sẽ được xác nhận bằng lượt mở ảnh trên CVAT (seq01: 5 lượt P1, xem `audit_log.csv`).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng nằm ở đồng bộ thời gian giữa camera và LiDAR, không phải calibration. Nếu sai calib thì mọi vật đều lệch như nhau, kể cả xe đỗ. Ở đây xe đỗ vẫn khớp, nên hình học camera–LiDAR đúng. Chỉ vật đang chuyển động mới lệch, một khoảng bằng tốc độ × độ trễ thời gian. Cách kiểm tra: độ lệch phải nằm dọc theo hướng xe chạy và tăng theo tốc độ xe, xe nhanh lệch nhiều hơn xe chậm. Mã: SNS/PRC (lệch đồng bộ thời gian giữa camera và LiDAR).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để seq05 là phép thử khách quan. Nếu xem kết quả seq05 rồi mới chỉnh ngưỡng, ngưỡng sẽ bị "may đo" cho đúng dữ liệu đó: muốn bắt cờ nào thì chỉnh cho cờ đó hiện ra. Khi đó không còn đo được script có thật sự phát hiện đúng lỗi hay không. Khóa ngưỡng từ trước còn giúp kết quả seq05 so sánh được với seq01, và giữ cho quỹ lượt mở ảnh được dùng công bằng, không bị đổi tiêu chí giữa chừng.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: 80 m/s (khoảng 288 km/h) là vô lý với xe con. Có hai khả năng:
     (a) Lỗi nhãn (LBL): ở frame nhảy, hộp bị đặt nhầm chỗ, hoặc track_id bị gán sang một xe khác (ID switch).
     (b) Lỗi thời gian hoặc frame: frame bị rơi hoặc lặp, hay timestamp sai, khiến quãng đường của nhiều frame bị chia cho thời gian của một frame.
     Trước khi mở ảnh, xem số liệu các track khác ở cùng frame đó. Nếu xe đỗ cũng "nhảy" thì nghiêng về (b), vì cả cảnh cùng bị ảnh hưởng. Sau đó dùng một lượt mở frame ngay sau bước nhảy, chọn camera nhìn thấy xe đó:
     - hộp nằm trên một xe khác hoặc chỗ trống → (a), lỗi nhãn;
     - hộp vẫn ôm đúng xe đó → (b): nhãn đúng, xe không thể đi 8 m trong 0,1 s, nên lỗi ở timestamp hoặc frame bị rơi (PRC).