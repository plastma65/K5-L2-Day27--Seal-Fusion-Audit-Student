# Báo cáo cá nhân — TranTuanAnh-2A202603230

## 1. Thông tin thành viên

- Họ tên: Trần Tuấn Anh
- MSSV: 2A202603230
- Email: GitHub `plastma65`
- Bí danh & vai trò trong nhóm: P3 · Trưởng nhóm + Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt); giữ máy CVAT `sequence_03`

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: ngưỡng do P1 Thịnh chốt; mình chạy thử bảng sức khỏe 4 sequence và chuyển số liệu căn cứ cho P1, trong đó rõ nhất là `moving_speed_ms`: xe đỗ (track 1–6) 0,36–0,75 m/s, xe chạy (track 7–10) 6,77–13,36 m/s, không track nào ở giữa, nên mọi ngưỡng trong khoảng (0,75; 6,77) đều tách đúng hai nhóm (P1 chọn 3,0). Mình cũng chỉ ra với `size_cv` mặc định 0,05 (báo khi lệch > 10%) thì bỏ sót hai track seq03 có `size_cv` ≈ 0,02; P1 hạ xuống 0,015 và về sau hai track này hóa ra là dấu vết của việc đổi ID 4 ↔ 6.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq03 / frame 3 / track 8 / cam05, cờ `moving_only` **đúng**. Cuboid ôm khít điểm LiDAR, nhưng trên ảnh cam05 các xe chạy lệch (xe 10 đáy hộp cao hơn đáy xe ~55 px, xe 7 chìa ~10 px, xe 8 ~4–5 px) trong khi xe đỗ 1 và 5 khớp; cùng frame trên cam03 xe 8 khớp. Chỉ xe chạy lệch và chỉ ở một camera nên là lệch đồng bộ (`SNS`/`PRC`), không phải nhãn. Lượt f11 cam05 cho thấy xe 8 vẫn lệch ~23 px, nên lỗi kéo dài quá khoảng f0–9 mà cờ báo.
- Một lần đổi ý khi thấy số liệu mới: ở seq03 f11 cam01 mình thấy hộp của track 10 nằm ở góc ảnh trên nền trống, không có thân xe, và nghi box ma. Đối chiếu số liệu thì cuboid 10 vẫn có ~360 điểm LiDAR ở mọi frame, và ở f11 xe đang chạy song song sát xe thu dữ liệu (x ≈ 1,5 m, gần ngang camera) nên cuboid nằm vắt qua mặt phẳng camera và CVAT chiếu bị vỡ. Mình đổi kết luận thành "không phải lỗi nhãn" và không tốn thêm lượt. Cũng nhờ ca này mà nhóm nhận ra dòng seq02 f10 cam05 track 8 (P5) cùng hiện tượng, nên mở thêm f3 cam05 để chốt seq02 sạch thay vì kết luận nhầm là lệch đồng bộ.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so **xe đỗ với xe chạy trên cùng camera, cùng frame**. Calibration làm mọi hộp dời như nhau bất kể vận tốc: seq01 cam03 từ f8 xe đỗ lệch ~18,7 px và xe chạy ~20,5 px (≈ 1,1°), trước f8 chỉ 1,4 và 2,9 px. Đồng bộ chỉ làm xe chạy lệch: seq03 cam05 xe đỗ 0–4 px còn xe chạy 15–92 px. Kèm theo một camera đối chứng cùng frame (cam03) để chắc lỗi nằm ở camera chứ không ở cuboid.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/` (`thresholds.yaml`, `audit_log.csv`, `flags_0N.csv`, `qc6.csv`, `decision.md`, `present.pdf`): là người duy nhất ghi `ket-qua/audit_log.csv` (giữ quỹ 30 lượt), trong đó 7 lượt seq03 do mình mở (reviewer P3: f3 cam05, f3 cam03, f11 cam05 track 8; f7, f10 cam01 track 2; f11, f12 cam01 track 4); ghi các lượt của P2, P5 theo dòng họ gửi.
- `TEAM.md` (bảng vai, mục T1), `plan.md` (chia vai ngẫu nhiên seed `seal-d27`, chia quỹ lượt), gắn và push tag `lock-d27` (commit `e8c41a3`).
- Các kết luận seq03 mình mở được dùng trong `flags_03.csv` (cột `checked`/`correct`), `check_report.md` và các dòng seq03 của `qc6.csv` / `decision.md`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng ở **đồng bộ thời gian** giữa LiDAR và camera, không phải calibration. Xe đỗ không di chuyển nên vẫn khớp, chứng tỏ nội/ngoại tham số đúng; xe chạy với vận tốc v bị lệch thời gian Δt nên hình chiếu trượt một khoảng ≈ v·Δt (ở đây ≈ 10 px), xe càng nhanh càng lệch. Mã nguyên nhân: **`SNS`** (cảm biến/đồng bộ; chấp nhận cả `PRC` nếu lệch do khâu xử lý timestamp). Đối chiếu dữ liệu nhóm: seq03 cam05 xe đỗ lệch 0–4 px, xe chạy lệch 15–92 px (đồng bộ); ngược với seq01 cam03 từ frame 8, xe đỗ ≈ 19 px và xe chạy ≈ 21 px lệch như nhau ≈ 1,1° (calibration, cũng `SNS`).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: (1) Chống rò rỉ và overfitting: seq05 là tập kiểm thử độc lập (blind hold-out), chỉ có giá trị khi ngưỡng được chọn **trước** khi thấy nó, nhờ vậy đo đúng khả năng tổng quát của bộ kiểm tra. (2) Chống chọn lọc kết quả: tag `lock-d27` ngăn việc sửa ngưỡng sau khi thấy cờ trên seq05 để làm đẹp precision. (3) Nhất quán: ngưỡng được hiệu chỉnh trên phân bố của seq01–04 (ví dụ box ma track 90 seq04 < 10 điểm LiDAR và không có box 2D; box sai kích thước track 5 seq04 dài 9,5 m; size drift track 3 seq01 +25%), nên áp nguyên bộ ngưỡng đó lên seq05 mới so được với kết quả trên seq01–04.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Ở 10 Hz (Δt = 0,1 s), 80 m/s nghĩa là tâm hộp nhảy ≈ 8 m giữa hai frame. Hai nguyên nhân: (1) **Đổi ID (ID switch)**: `track_id` của xe A bị gán sang xe B cách ≈ 8 m, ví dụ seq03 track 4 ↔ 6 cùng nhảy 84 m/s ở frame 11→12, và `size_cv` hai track ≈ 0,02 vì kích thước hai xe bị tráo; (2) **Hộp nhảy / sai box**: vẫn một xe nhưng hộp bị đặt lệch hoặc kéo giãn ở một frame (do che khuất, nhiễu điểm), hoặc timestamp hỏng làm Δt quá nhỏ. Một lượt mở ảnh để phân biệt: mở **frame sau cú nhảy** (ví dụ seq03 frame 12, cam01) xem cuboid mang `track_id` đó: nếu hộp vẫn ôm khít một xe thật có điểm LiDAR, nhưng là xe vốn mang ID kia → **ID switch** (`LBL`); nếu hộp nằm lệch khỏi thân xe hoặc không ôm xe nào → **hộp sai** (`LBL`).
