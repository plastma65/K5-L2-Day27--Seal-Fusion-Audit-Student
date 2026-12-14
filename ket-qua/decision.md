# Quyết định bàn giao · Day 27

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| sequence_03 | cam05 toàn đoạn | Rework · `SNS` | Xe 8 lệch ~4–5 px (f3), ~23 px (f11); xe 10 lệch ~55 px; xe đỗ 1, 5 khớp; cam03 cùng frame khớp. Lỗi kéo dài quá f9 | Xác định lại timestamp camera-LiDAR (hoặc hiệu chỉnh sai số đồng bộ) rồi chạy lại cam05 |
| sequence_03 | track 2, f6–9 | Rework · `LBL` | Đầu xe lật 180° rồi lật lại trong 4 frame (xe đỗ); 16/20 frame còn lại một hướng | Sửa nhãn hướng đoạn f6–9, giữ hướng của 16 frame còn lại |
| sequence_03 | track 4/6, f12–19 | Rework · `LBL` | Hai ID đổi chỗ từ f12; size_drift f12–19 là hệ quả (cờ sai họ lỗi) | Gán lại ID đúng xe, kiểm f13–18 |
| sequence_03 | track 10, cam01 f11 | Không phải lỗi | Hộp lạc ở góc ảnh nhưng có ~360 điểm LiDAR: CVAT chiếu sai khi hộp nằm sau camera, xe chạy ngang | Không cần sửa |
| sequence_02 | toàn sequence | Release | 0 cờ; residual trung vị 1,4–4,6 px < 6 px (`moving_px`) và < 9 px (0,5°) | – |
| sequence_01 | cam03 từ frame 8 (calib_step) | Rework · `SNS` | 1 cờ `calib_step` 1,10° f8–19: f8 xe đỗ t4 19,0 px, xe chạy t7 23,6 px cùng chiều; f7 chỉ 0,8–3,0 px; f15 vẫn 13,3–28,5 px; cam01/05 cùng frame 1,3–6,5 px | Hiệu chỉnh extrinsic cam03 từ f8 rồi chạy lại cam03 |
| sequence_01 | track 3, f10–19 (size_drift) | Rework · `LBL` | Điểm LiDAR dài 4,32–4,35 m ở mọi frame (f2, f6, f9, f10, f15, f19), cuboid 5,44 m từ f10 → thừa ~0,55 m mỗi đầu | Kéo cuboid track 3 về 4,35 m ở f10–19 |
| sequence_04 | track 5 (size_plausible) | Hold | `l_mean` = 9,50 m ngoài khoảng [3,0; 6,0] m; residual 8,5 px | Chờ xem ba hình chiếu track 5 (Lâm, f5 cam01) |
| sequence_04 | track 90 (no_support) | Hold | < 10 điểm LiDAR trong f4–11 (8 frame) | Chờ xem LiDAR + ảnh f8 cam01/cam05 |
| sequence_05 | cam01 từ f12 | Rework · `SNS` | f12: hộp lệch ~12 px sang trái (xe đỗ +13,3, xe chạy +11,3 px, cùng chiều), cam03 cùng frame −1,2 px, f19 vẫn ~18 px | Hiệu chỉnh extrinsic cam01 rồi chạy lại |
| sequence_05 | track 3/8 từ f15 | Rework · `LBL` | Hai ID đổi chỗ ở f15 (f14: 3 ở xe đỗ x=18,9, 8 ở xe chạy x=14,3) và giữ đến f19; implied_speed 95/91 m/s là hệ quả | Gán lại ID đúng xe |

Mã nguyên nhân: `LBL` (người gán nhãn; box ma chấp nhận cả `MDL`), `MDL` (mô hình tiền gán nhãn / box ma), `SNS` (cảm biến/calib; đồng bộ chấp nhận cả `PRC`), `PRC` (quy trình/xử lý dữ liệu; đồng bộ chấp nhận cả `SNS`).
