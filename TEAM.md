# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): Seal (`SEAL` khi chạy `push_cvat_labels.py --group`)
- Lớp / Level: L2
- Nhánh thực hiện: A
- Repo nhóm: https://github.com/plastma65/K5-L2-Day27--Seal-Fusion-Audit-Student
- Chia vai và sequence: **ngẫu nhiên** bằng `random.Random("seal-d27")` (xem [plan.md](plan.md))

## Thành viên

Điền đầy đủ thành viên (4–5 người). Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Nguyễn Tiến Thịnh | 2A202603354 | GitHub `thinhnguyen83205` | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố); giữ máy CVAT `sequence_01` |
|   2 | Doãn Tùng Lâm | 2A202603227 | GitHub `doantunglam` | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ tên tệp); giữ máy CVAT `sequence_04` |
|   3 | Trần Tuấn Anh | 2A202603230 | GitHub `plastma65` | P3 | Trưởng nhóm + Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt); giữ máy CVAT `sequence_03` |
|   4 | Nguyễn Đức Hạnh | 2A202603344 | GitHub `duchanhdev` | P4 | Trưởng QC (`qc6.csv`, `decision.md`, kiểm mỗi nhận định có một con số); giữ máy CVAT `sequence_05` (hold-out) |
|   5 | Hoàng Mạnh Hùng | 2A202604046 | GitHub `hung096849` | P5 | Điều phối (giữ giờ, 5 slide `present.pdf`, `group_report.md`); giữ máy CVAT `sequence_02` |

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. Trưởng nhật ký là người duy nhất ghi `audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: 1–6 (`speed_ms` 0,36–0,58 m/s)
- Xe chạy track: 7–10 (`speed_ms` 6,77–13,36 m/s)
- Nhân chứng đang bất đồng (nếu có): không. Ở frame 0, LiDAR, ảnh và cuboid khớp trên cả cam01, cam03, cam05: độ lệch hình chiếu 0,3–3,4 px (< 9 px ≈ 0,5°), mọi cuboid có 364–383 điểm LiDAR, nên frame 0 chưa có dấu hiệu lệch calibration hay lệch đồng bộ. Ghi nhận theo số liệu script (P1 Thịnh); xác nhận bằng mắt trên CVAT task `D27-SEAL-seq01` bổ sung sau. Đối chiếu: lệch calibration cam03 chỉ bắt đầu từ frame 8 (`flags_01.csv`).

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

```text
report/team/MSSV_HoTen.md
```

Tên tệp của nhóm: `2A202603354_NguyenTienThinh.md`, `2A202603227_DoanTungLam.md`, `2A202603230_TranTuanAnh.md`, `2A202603344_NguyenDucHanh.md`, `2A202604046_HoangManhHung.md`.
