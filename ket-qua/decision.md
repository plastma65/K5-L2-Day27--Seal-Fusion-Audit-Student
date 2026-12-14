# Quyết định bàn giao · Day 27

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| sequence_02 | toàn sequence | Release | 0 cờ; residual trung vị 1,4–4,6 px < 6 px (`moving_px`) và < 9 px (0,5°) | – |
| sequence_01 | cam03 từ frame 8 (calib_step) | Hold | 1 cờ `calib_step` 1,10° f8–19; xe đỗ 18,7 px và xe chạy 20,5 px (trước f8: 1,4 và 2,9 px) | Chờ xác nhận 2 lượt mở ảnh f7/f8 cam03 track 4 (Thịnh) trong audit_log |
| sequence_03 | cam05 từ frame 0 (moving_only) | Hold | 1 cờ `moving_only` 9,7 px f0–9; xe đỗ 2,0 px, xe chạy 13,6 px (f0–7), 9,6 px cả đoạn f0–19 | Chờ xác nhận lượt mở ảnh cam05 của Tuấn Anh |
| sequence_03 | track 2 (yaw_flip) | Hold | `max_yaw_jump_deg` = 180° trong 0,1 s | Chờ xem top view track 2 |
| sequence_03 | track 4, 6 (implied_speed) | Hold | `implied_speed` 84 m/s ở f11–12 (> 30 m/s) | Chờ xem f11/f12: cùng xe hay ID swap |
| sequence_04 | track 5 (size_plausible) | Hold | `l_mean` = 9,50 m ngoài khoảng [3,0; 6,0] m; residual 8,5 px | Chờ xem 3 hình chiếu track 5 (Lâm, f5 cam01) |
| sequence_04 | track 90 (no_support) | Hold | < 10 điểm LiDAR trong f4–11 (8 frame) | Chờ xem LiDAR + ảnh f8 cam01/cam05 |
| sequence_05 | toàn sequence (hold-out) | Hold | `sync_signature=chua_kiem`; chưa chạy vì chưa có tag `lock-d27` | Sau tag: chạy đúng 1 lần `fusion_checks_l2.py` trên seq05, rồi mở ảnh theo cờ (quỹ còn lại) |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`). `qc6.csv` chỉ điền `main_root_cause` sau khi cờ được xác nhận bằng lượt mở ảnh.
