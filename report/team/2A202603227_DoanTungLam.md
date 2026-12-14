# Báo cáo cá nhân — DoanTungLam-2A202603227

## 1. Thông tin thành viên

- Họ tên: Doãn Tùng Lâm
- MSSV: 2A202603227
- Email: doantunglam.work@gmail.com
- Bí danh & vai trò trong nhóm: P2, Người chạy lệnh (giữ máy CVAT `sequence_04`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: ngưỡng do P1 chốt; tôi đối chiếu lại với `track_health_01..04.csv` trước khi chạy `fusion_checks_l2.py`. `moving_px: 6.0`: residual trung vị mỗi track nhiều nhất 8,5 px (seq04 track 5), phần lớn 1,4–4,8 px, nên 6 px nằm trên nền nhiễu và dưới 9 px (0,5°). `calib_min_frames: 3` loại các lần vượt 9 px lẻ 1–2 frame.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq04 / frame 0 / track 5 / cam05: `size_plausible` báo l = 9,5 m, hộp dài bất thường so với thân xe, cờ đúng (lỗi nhãn, `LBL`). Thêm seq04 / frame 6 / track 90 / cam01: `no_support`, hộp không ôm vật thật (box ma), cờ đúng.
- Một lần đổi ý khi thấy số liệu mới: lúc đầu tôi điền `correct=yes` cho cả hai cờ `size_drift` seq03 (track 4, 6, f12–19) vì nhật ký có ghi đúng bất thường. Sau khi P3 chỉ ra cuboid vẫn ôm khít xe thật và kích thước chỉ đi theo xe khi hai ID đổi chỗ (GUIDELINE 2.2), tôi đổi thành `correct=no`: lỗi thật là đổi ID đã tính ở `implied_speed` (2/2), nên precision `size_drift` seq03 là 0/2.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so xe đỗ với xe chạy trên cùng camera. Seq01 cam03 f8–19: xe đỗ 18,7 px, xe chạy 20,5 px (cùng lệch, bước nhảy từ f8) là calibration. Seq03 cam05 f0–7: xe đỗ 2,0 px, xe chạy 13,6 px (chỉ xe chạy lệch) là đồng bộ.

## 3. Bằng chứng

- `ket-qua/track_health_01..04.csv` (41 track), `ket-qua/flags_01..04.csv` (10 cờ: seq01 2, seq02 0, seq03 6, seq04 2), `ket-qua/check_report.md` (bảng px xe đỗ / xe chạy). Commit `d9054c8`.
- Cột `checked`/`correct`: `flags_03.csv` (6 cờ, `size_drift` = no), `flags_04.csv` (2 cờ đúng), `flags_01.csv` (`calib_step` đúng), `flags_holdout.csv` (3/3 đúng). `flags_holdout.csv` chạy đúng một lần sau tag `lock-d27` (commit `f77462c`), kết quả: `calib_step` cam01 f12–19 (0,75°), `implied_speed` track 3 và 8 f14–15 (95 và 91 m/s).
- Số px xe đỗ / xe chạy trong `check_report.md`, gồm seq05 cam01 f12–19: xe đỗ 13,4 px, xe chạy 12,4 px (f0–11: 2,3 và 2,1 px).
- Cách kiểm lại gợi ý của AI (theo RULES): AI chỉ dùng trên số liệu và mã nguồn, không đưa ảnh vào. Mọi con số px được tính bằng `fusion_checks_l2.py` và đối chiếu với `labels.json`; mọi kết luận về lỗi dựa trên lượt mở ảnh của P1, P3, P4, P5 và bản thân trong `audit_log.csv`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Xe đỗ khớp nhưng xe chạy lệch nghĩa là độ lệch phụ thuộc vận tốc: đây là lệch đồng bộ thời gian giữa ảnh và LiDAR, không phải calibration (calibration làm xe đỗ lệch như xe chạy). Xe chạy ở vận tốc v trong khoảng lệch dt thì đi thêm v·dt, nên hộp tụt lại sau xe. Mã nguyên nhân: `SNS` hoặc `PRC` (cả hai được chấp nhận cho đồng bộ), ví dụ seq03 cam05 (xe đỗ 2,0 px, xe chạy 13,6 px).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Hold-out là phép thử độc lập. Nếu xem kết quả seq05 rồi mới chỉnh ngưỡng thì ngưỡng bị may đo cho đúng dữ liệu đó và không còn đo được script có tổng quát hóa hay không. Khóa ngưỡng bằng tag `lock-d27` rồi chạy seq05 đúng một lần giúp precision và recall của hold-out đáng tin.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân: (a) ID swap, `track_id` nhảy sang xe khác nên vị trí nhảy vài chục mét trong 0,1 s; (b) timestamp bị thiếu frame làm `dt` quá nhỏ. Mở frame k và k+1 của track đó trong CVAT: nếu cuboid frame k+1 nằm trên xe khác (hoặc hai track đổi chỗ cùng cặp frame) thì là ID swap, nếu vẫn cùng một xe thì kiểm timestamp. Ví dụ seq03 track 4 và 6 f11→12 và seq05 track 3 và 8 f14→15 đều là ID swap (`LBL`).
