# Bảng đúng/sai của bộ kiểm tra · Day 27

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 01, 05 | 2 (01 cam03 f8–19; 05 cam01 f12–19) | 2 | 2 | 0 | 2/2 | seq01: P1 xem f7, f8, f15 cam03; seq05 (hold-out): P4 xem f11, f12, f19 cam01, cam03 đối chứng |
| implied_speed (hold-out) | 05 | 2 (t3, t8, f14–15) | 2 | 2 | 0 | 2/2 | ID 3 và 8 đổi chỗ từ f15 (LBL) |
| moving_only | 03 | 1 (cam05, f0–9) | 1 | 1 | 0 | 1/1 | audit: seq03 f3, f11 cam05; cam03 đối chứng khớp |
| size_plausible | 04 | 1 (track 5) | 1 | 1 | 0 | 1/1 | seq04 t5 f0 cam05: hộp dài bất thường so với thân xe (l=9,5 m) |
| size_drift | 01, 03 | 3 (01 t3; 03 t4, t6) | 3 | 1 | 2 | 1/3 | seq01 t3: P1 xem f2, f6, f15 cam01, cuboid 4,35 m khít LiDAR rồi 5,44 m thừa ~0,55 m mỗi đầu ở f15 (LBL, đúng). seq03 t4/t6 chỉ 1%, hệ quả của ID switch, cuboid ôm khít xe thật: sai họ lỗi (GUIDELINE 2.2) |
| yaw_flip | 03 | 1 (t2, f6–9) | 1 | 1 | 0 | 1/1 | đảo 180° so với chính track; chưa chắc đầu xe thật |
| implied_speed | 03 | 2 (t4, t6, f11–12) | 2 | 2 | 0 | 2/2 | ID 4 và 6 đổi chỗ ở f12 (LBL) |
| no_support | 04 | 1 (track 90, f4–11) | 1 | 1 | 0 | 1/1 | seq04 t90 f6 cam01: hộp không ôm vật thật (box ma) |

Sequence sạch (nếu có) và ngưỡng đã chỉnh vì nó: sequence_02 không có cờ nào. Độ lệch trung vị mọi camera 1,5–3,1 px (xe đỗ và xe chạy), thấp hơn nhiều so với 6 px của `moving_px` và 9 px của 0,5°; chưa thấy dấu hiệu ngưỡng quá lỏng. (TODO: xác nhận bằng ≥1 lượt xem nếu còn quỹ.)

Phân biệt đồng bộ và calibration (trung vị px của residual hình chiếu, tính bằng script, chưa tốn lượt):

- **Calibration, seq 01 cam03, f8–19:** xe đỗ 18,7 px và xe chạy 20,5 px (trước f8: 1,4 và 2,9 px). Cả hai nhóm lệch như nhau, bước nhảy giữ nguyên từ f8; cờ calib_step 1,10°.
- **Đồng bộ, seq 03 cam05, f0–9:** xe đỗ 2,0 px, xe chạy 13,6 px (f0–7); cả đoạn f0–19 xe chạy 9,6 px so với xe đỗ 2,1 px. Chỉ xe chạy lệch nên là đồng bộ, không phải calibration.
- **Calibration, seq 05 cam01, f12–19 (hold-out, P4 đã xác nhận bằng ảnh):** xe đỗ 13,4 px và xe chạy 12,4 px (f0–11: 2,3 và 2,1 px). Hai nhóm lệch như nhau từ f12 nên là calibration, cờ calib_step 0,75°. cam03 và cam05 bình thường (1,7–2,9 px).
- Các camera còn lại: xe đỗ và xe chạy đều 1,4–3,3 px.


Cảnh báo seq02 đã được giải: lượt f10 cam05 bị vỡ hình chiếu CVAT (cuboid vắt qua mặt phẳng camera), lượt f3 cam05 xác nhận sạch (3 xe chạy 8, 9, 10 khớp), nên không có dấu hiệu ngưỡng quá lỏng.

Hold-out seq05 (chạy một lần sau `lock-d27`): 3 cờ, chưa xem trong CVAT. `calib_step` cam01 f12–19; `implied_speed` track 3 (đỗ, 0,7 m/s) và track 8 (chạy, 6,2 m/s) f14–15, nghi đổi ID giữa một xe đỗ và một xe chạy.
