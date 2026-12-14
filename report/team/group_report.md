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
- Quỹ lượt mở ảnh đã dùng: `...` lượt (chi tiết trong `ket-qua/audit_log.csv`)

...

Tách calibration và đồng bộ: ...

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong `ket-qua/flags_holdout.csv` sau tag `lock-d27`:

...

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong `ket-qua/qc6.csv` và `ket-qua/decision.md`):

...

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
