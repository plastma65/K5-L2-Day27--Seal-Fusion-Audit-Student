# Báo cáo cá nhân — TranTuanAnh-2A202603230

## 1. Thông tin thành viên

- Họ tên: Trần Tuấn Anh
- MSSV: 2A202603230
- Email: GitHub `plastma65`
- Bí danh & vai trò trong nhóm: P3 · Trưởng nhóm + Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt); giữ máy CVAT `sequence_03`

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: ...
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): ...
- Một lần đổi ý khi thấy số liệu mới: ...
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: ...

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/` (`thresholds.yaml`, `audit_log.csv`, `flags_0N.csv`, `qc6.csv`, `decision.md`, `present.pdf`): ...

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng ở **đồng bộ thời gian** giữa LiDAR và camera, không phải calibration. Xe đỗ không di chuyển nên vẫn khớp, chứng tỏ nội/ngoại tham số đúng; xe chạy với vận tốc v bị lệch thời gian Δt nên hình chiếu trượt một khoảng ≈ v·Δt (ở đây ≈ 10 px), xe càng nhanh càng lệch. Mã nguyên nhân: **`SNS`** (cảm biến/đồng bộ; chấp nhận cả `PRC` nếu lệch do khâu xử lý timestamp). Đối chiếu dữ liệu nhóm: seq03 cam05 xe đỗ lệch 0–4 px, xe chạy lệch 15–92 px (đồng bộ); ngược với seq01 cam03 từ frame 8, xe đỗ ≈ 19 px và xe chạy ≈ 21 px lệch như nhau ≈ 1,1° (calibration, cũng `SNS`).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: (1) Chống rò rỉ và overfitting: seq05 là tập kiểm thử độc lập (blind hold-out), chỉ có giá trị khi ngưỡng được chọn **trước** khi thấy nó, nhờ vậy đo đúng khả năng tổng quát của bộ kiểm tra. (2) Chống chọn lọc kết quả: tag `lock-d27` ngăn việc sửa ngưỡng sau khi thấy cờ trên seq05 để làm đẹp precision. (3) Nhất quán: ngưỡng được hiệu chỉnh trên phân bố của seq01–04 (ví dụ box ma track 90 seq04 < 10 điểm LiDAR và không có box 2D; box sai kích thước track 5 seq04 dài 9,5 m; size drift track 3 seq01 +25%), nên áp nguyên bộ ngưỡng đó lên seq05 mới so được với kết quả trên seq01–04.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Ở 10 Hz (Δt = 0,1 s), 80 m/s nghĩa là tâm hộp nhảy ≈ 8 m giữa hai frame. Hai nguyên nhân: (1) **Đổi ID (ID switch)**: `track_id` của xe A bị gán sang xe B cách ≈ 8 m, ví dụ seq03 track 4 ↔ 6 cùng nhảy 84 m/s ở frame 11→12, và `size_cv` hai track ≈ 0,02 vì kích thước hai xe bị tráo; (2) **Hộp nhảy / sai box**: vẫn một xe nhưng hộp bị đặt lệch hoặc kéo giãn ở một frame (do che khuất, nhiễu điểm), hoặc timestamp hỏng làm Δt quá nhỏ. Một lượt mở ảnh để phân biệt: mở **frame sau cú nhảy** (ví dụ seq03 frame 12, cam01) xem cuboid mang `track_id` đó: nếu hộp vẫn ôm khít một xe thật có điểm LiDAR, nhưng là xe vốn mang ID kia → **ID switch** (`LBL`); nếu hộp nằm lệch khỏi thân xe hoặc không ôm xe nào → **hộp sai** (`LBL`).
