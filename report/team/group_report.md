# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: Seal (mã CVAT `SEAL`), lớp L2
- Nhánh thực hiện: A (chỉ chỉnh ngưỡng, giữ 6 luật viết sẵn)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md); kế hoạch và quỹ lượt: [plan.md](../../plan.md); chuẩn phán cờ: [GUIDELINE.md](../../GUIDELINE.md)

Cách làm: đo bằng script trước (`labkit --health`, `fusion_checks_l2.py`), chỉ mở ảnh CVAT ở cờ mà số liệu chỉ tới, mỗi lượt một dòng `audit_log.csv` do P3 ghi. Phân biệt calibration và đồng bộ bằng cách so độ lệch hình chiếu của xe đỗ với xe chạy trên cùng camera.

Các mục 2–4 dưới đây do `python scripts/build_present.py --only report` sinh từ tệp trong `ket-qua/`, để mọi con số khớp với hồ sơ. Không sửa tay trong vùng đánh dấu; sửa tệp nguồn rồi chạy lại.

<!-- auto:build_present begin -->

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27`: xem `ket-qua/thresholds.yaml`
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem `ket-qua/check_report.md`
- Quỹ lượt mở ảnh đã dùng: `24 / 30` lượt (chi tiết trong `ket-qua/audit_log.csv`)
- Theo sequence: seq01 6, seq02 3, seq03 7, seq04 2, seq05 6

Precision trên seq01–04 (cờ seq05 hold-out tính riêng ở mục 3):

| Luật | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) |
| --- | ---: | ---: | ---: | ---: | --- |
| calib_step | 1 | 1 | 1 | 0 | 1/1 |
| moving_only | 1 | 1 | 1 | 0 | 1/1 |
| size_plausible | 1 | 1 | 1 | 0 | 1/1 |
| size_drift | 3 | 3 | 1 | 2 | 1/3 |
| implied_speed | 2 | 2 | 2 | 0 | 2/2 |
| no_support | 1 | 1 | 1 | 0 | 1/1 |
| yaw_flip | 1 | 1 | 1 | 0 | 1/1 |

Tách calibration và đồng bộ (trung vị px xe đỗ / xe chạy, từ `check_report.md`):

- Calibration, seq 01 cam03, f8–19: xe đỗ 18,7 px và xe chạy 20,5 px (trước f8: 1,4 và 2,9 px). Cả hai nhóm lệch như nhau, bước nhảy giữ nguyên từ f8; cờ calib_step 1,10°.
- Đồng bộ, seq 03 cam05, f0–9: xe đỗ 2,0 px, xe chạy 13,6 px (f0–7); cả đoạn f0–19 xe chạy 9,6 px so với xe đỗ 2,1 px. Chỉ xe chạy lệch nên là đồng bộ, không phải calibration.
- Calibration, seq 05 cam01, f12–19 (hold-out, P4 đã xác nhận bằng ảnh): xe đỗ 13,4 px và xe chạy 12,4 px (f0–11: 2,3 và 2,1 px). Hai nhóm lệch như nhau từ f12 nên là calibration, cờ calib_step 0,75°. cam03 và cam05 bình thường (1,7–2,9 px).
- Các camera còn lại: xe đỗ và xe chạy đều 1,4–3,3 px.

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

- Tổng 3 cờ: `calib_step` 1, `implied_speed` 2
- Đã mở ảnh xác nhận: 3/3 đúng

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

- Phiếu QC 6: 15 camera × sequence: Rework 5, Release 9, Hold 1
- `decision.md`: 11 đơn vị

| Sequence | Đơn vị (camera/track/đoạn) | Quyết định | Con số làm bằng chứng | Điều kiện |
| --- | --- | --- | --- | --- |
| sequence_03 | cam05 toàn đoạn | Rework · SNS | Xe 8 lệch ~4–5 px (f3), ~23 px (f11); xe 10 lệch ~55 px; xe đỗ 1, 5 khớp; cam03 cùng frame khớp. Lỗi kéo dài quá f9 | Xác định lại timestamp camera-LiDAR (hoặc hiệu chỉnh sai số đồng bộ) rồi chạy lại cam05 |
| sequence_03 | track 2, f6–9 | Rework · LBL | Đầu xe lật 180° rồi lật lại trong 4 frame (xe đỗ); 16/20 frame còn lại một hướng | Sửa nhãn hướng đoạn f6–9, giữ hướng của 16 frame còn lại |
| sequence_03 | track 4/6, f12–19 | Rework · LBL | Hai ID đổi chỗ từ f12; size_drift f12–19 là hệ quả (cờ sai họ lỗi) | Gán lại ID đúng xe, kiểm f13–18 |
| sequence_03 | track 10, cam01 f11 | Không phải lỗi | Hộp lạc ở góc ảnh nhưng có ~360 điểm LiDAR: CVAT chiếu sai khi hộp nằm sau camera, xe chạy ngang | Không cần sửa |
| sequence_02 | toàn sequence | Release | 0 cờ; residual trung vị 1,4–4,6 px < 6 px (moving_px) và < 9 px (0,5°) | – |
| sequence_01 | cam03 từ frame 8 (calib_step) | Rework · SNS | 1 cờ calib_step 1,10° f8–19: f8 xe đỗ t4 19,0 px, xe chạy t7 23,6 px cùng chiều; f7 chỉ 0,8–3,0 px; f15 vẫn 13,3–28,5 px; cam01/05 cùng frame 1,3–6,5 px | Hiệu chỉnh extrinsic cam03 từ f8 rồi chạy lại cam03 |
| sequence_01 | track 3, f10–19 (size_drift) | Rework · LBL | Điểm LiDAR dài 4,32–4,35 m ở mọi frame (f2, f6, f9, f10, f15, f19), cuboid 5,44 m từ f10 → thừa ~0,55 m mỗi đầu | Kéo cuboid track 3 về 4,35 m ở f10–19 |
| sequence_04 | track 5 (size_plausible) | Hold | l_mean = 9,50 m ngoài khoảng [3,0; 6,0] m; residual 8,5 px | Chờ xem ba hình chiếu track 5 (Lâm, f5 cam01) |
| sequence_04 | track 90 (no_support) | Hold | < 10 điểm LiDAR trong f4–11 (8 frame) | Chờ xem LiDAR + ảnh f8 cam01/cam05 |
| sequence_05 | cam01 từ f12 | Rework · SNS | f12: hộp lệch ~12 px sang trái (xe đỗ +13,3, xe chạy +11,3 px, cùng chiều), cam03 cùng frame −1,2 px, f19 vẫn ~18 px | Hiệu chỉnh extrinsic cam01 rồi chạy lại |
| sequence_05 | track 3/8 từ f15 | Rework · LBL | Hai ID đổi chỗ ở f15 (f14: 3 ở xe đỗ x=18,9, 8 ở xe chạy x=14,3) và giữ đến f19; implied_speed 95/91 m/s là hệ quả | Gán lại ID đúng xe |

<!-- auto:build_present end -->

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

| Bí danh | Thành viên | Phần việc chính |
| --- | --- | --- |
| P1 | Nguyễn Tiến Thịnh | `ket-qua/thresholds.yaml`, `GUIDELINE.md`; máy CVAT seq01 |
| P2 | Doãn Tùng Lâm | `track_health_01..04.csv`, `flags_01..04.csv`, `flags_holdout.csv`, `check_report.md`; máy CVAT seq04 |
| P3 | Trần Tuấn Anh | `TEAM.md`, `plan.md`, `audit_log.csv`, tag `lock-d27`; máy CVAT seq03 |
| P4 | Nguyễn Đức Hạnh | `qc6.csv`, `decision.md`; máy CVAT seq05 (hold-out) |
| P5 | Hoàng Mạnh Hùng | `present.pdf`, `group_report.md` (dựng bằng `scripts/build_present.py`), giữ giờ; máy CVAT seq02 |

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md`.
- AI: chỉ dùng trên số liệu và mã nguồn (không đưa ảnh vào). Script dựng slide do AI gợi ý; nhóm kiểm lại bằng cách đối chiếu từng con số trên slide với dòng tương ứng trong `ket-qua/`.
- Phần cộng điểm Xưởng tính năng CVAT: chưa làm.
