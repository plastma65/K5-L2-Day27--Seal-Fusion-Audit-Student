# Kế hoạch nhóm Seal · Day 27 Kiểm định hợp nhất Camera–LiDAR

- Lớp: L2 · Fork: https://github.com/plastma65/K5-L2-Day27--Seal-Fusion-Audit-Student · Mã nhóm CVAT: `SEAL`
- Lead: Trần Tuấn Anh (`plastma65`) · Nhóm **5 người** · Nhánh **A** (chỉ chỉnh ngưỡng; nâng B/C hoặc làm điểm cộng CVAT nếu dư giờ).
- Mục tiêu: đo bằng script, **chỉ mở ảnh nơi số liệu chỉ tới** (quỹ 30 lượt), gán nguyên nhân gốc `LBL/MDL/SNS/PRC` và quyết định Release / Hold / Rework cho từng camera × sequence.
- **Liêm chính (RULES):** không commit dữ liệu (`data/`, zip, ảnh, ảnh chụp CVAT), không commit mật khẩu CVAT. AI chỉ dùng trên số liệu/mã nguồn, **không đưa ảnh vào AI**; ghi rõ cách nhóm kiểm lại gợi ý.

## 1. Chia việc ngẫu nhiên

Ai chạy lại cũng ra đúng kết quả:

```python
import random
mem = ['Tran Tuan Anh', 'Doan Tung Lam', 'Nguyen Duc Hanh', 'Hoang Manh Hung', 'Nguyen Tien Thinh']
r = random.Random('seal-d27')
roles = mem[:]; r.shuffle(roles)   # P1..P5
seqm  = mem[:]; r.shuffle(seqm)    # máy CVAT seq01, seq02, seq03, seq04, seq05 (hold-out)
```

Kết quả: `roles = [Thịnh, Lâm, Tuấn Anh, Hạnh, Hùng]`, `seqm = [Thịnh, Hùng, Tuấn Anh, Lâm, Hạnh]`.

| Bí danh | Thành viên | GitHub | Vai | Máy CVAT giữ | File làm chủ (chỉ người này sửa) |
| --- | --- | --- | --- | --- | --- |
| P1 | Nguyễn Tiến Thịnh | `thinhnguyen83205` | **Trưởng guideline** | `sequence_01` (+ ghi nhận T1) | `ket-qua/thresholds.yaml` |
| P2 | Doãn Tùng Lâm | `doantunglam` | **Người chạy lệnh** | `sequence_04` | `ket-qua/track_health_01..04.csv`, `ket-qua/flags_01..04.csv` (cột `checked`/`correct`), `ket-qua/flags_holdout.csv`, `ket-qua/check_report.md` |
| P3 | Trần Tuấn Anh | `plastma65` | **Trưởng nhóm + Trưởng nhật ký** | `sequence_03` | `TEAM.md`, `plan.md`, `ket-qua/audit_log.csv` (người **duy nhất** ghi), tag `lock-d27` |
| P4 | Nguyễn Đức Hạnh | `duchanhdev` | **Trưởng QC** | `sequence_05` (hold-out) | `ket-qua/qc6.csv`, `ket-qua/decision.md` |
| P5 | Hoàng Mạnh Hùng | `hung096849` | **Điều phối** (giữ giờ) | `sequence_02` | `ket-qua/present.pdf` (5 slide), `report/team/group_report.md` |

Mỗi người luôn làm thêm: `report/team/<MSSV>_<HoTen>.md` (chép từ `report/team/MSSV_HoTen.md`, điền đủ 3 câu Exit ticket).

## 2. Chuẩn bị (trước giờ lab, mỗi người)

1. **Clone fork nhóm**, đặt email `noreply` GitHub của mình:
   ```powershell
   git clone https://github.com/plastma65/K5-L2-Day27--Seal-Fusion-Audit-Student.git
   cd K5-L2-Day27--Seal-Fusion-Audit-Student
   python -m pip install -r requirements.txt
   python check_setup.py
   ```
2. **Nâng CVAT lên ≥ v2.84** (Day 26 mình dùng 2.81.0, bản đó **không chiếu cuboid lên ảnh**). Mở Docker Desktop, rồi trong **Git Bash** (không phải PowerShell):
   ```bash
   bash scripts/upgrade_cvat.sh "<đường-dẫn-thư-mục-cvat-của-bạn>"
   ```
   Script tự sao lưu volume rồi lên **v2.85.0** (tải vài GB, làm sớm). Xong vào `http://localhost:8080` → **About** phải ≥ 2.84.
3. Đầu buổi coach phát `day27_practice.zip` → giải nén vào `data/` trong repo (đã nằm trong `.gitignore`):
   ```powershell
   python check_setup.py --data data --cvat-url http://localhost:8080
   ```
   Nếu gói có thư mục `coach/` → **dừng, báo lead + coach**.
4. **Tạo task CVAT cho sequence mình giữ** (thay `0N` và `<tai-khoan>`; mật khẩu nhập khi script hỏi, **không ghi vào tệp**):
   ```powershell
   python scripts/build_cvat_task.py --seq data/sequence_0N --out ../d27-cvat/seq0N.zip
   python scripts/push_cvat_labels.py create --seq data/sequence_0N --zip ../d27-cvat/seq0N.zip --group SEAL --host http://localhost:8080 --user <tai-khoan>
   ```
   Mở job `D27-SEAL-seq0N`, bật ảnh camera: phải thấy cuboid chiếu lên `cam01`, `cam03`, `cam05`. Hạnh (seq05) chỉ làm bước này **sau khi** có tag `lock-d27` và coach phát `day27_holdout_seq05.zip`.

## 3. Quy trình mở ảnh (quỹ 30 lượt)

Mắt người là tài nguyên đắt: **chạy script không tốn lượt, mở ảnh mới tốn**. Một lượt = một bộ (sequence, frame, camera) mới, gắn với một `track_id`. Xem lại ảnh đã mở không tốn thêm.

| Giới hạn | Số |
| --- | --- |
| Cả nhóm | ≤ 30 lượt |
| Mỗi sequence | ≤ 10 lượt |
| Mỗi track | ≤ 3 lượt |

**Chia quỹ dự kiến:** seq01–04 mỗi sequence **6 lượt** (= 24), giữ **6 lượt** cho seq05 hold-out. Seq nào nhiều cờ thì xin thêm từ lead, không tự vượt.

Quy trình mỗi lượt:

1. Lâm (P2) chọn cờ trong `flags_0N.csv` → gửi lên nhóm: `seq / frame / cam / track_id / luật / giá trị`.
2. **Chủ máy** của sequence đó mở đúng frame + camera trong CVAT, nhìn, rồi trả lời **1 dòng**: `seq | frame | track | cam | reviewer (P1..P5) | reason | finding`.
3. **Tuấn Anh (P3)** ghi dòng đó vào `ket-qua/audit_log.csv` (người duy nhất ghi) và báo số lượt còn lại.
4. Lâm (P2) điền `checked=yes`, `correct=yes|no` vào dòng cờ tương ứng.

Mỗi luật xem **≥ 3 cờ** (hoặc tất cả nếu ít hơn 3). Precision ghi dạng **đúng/đã xem** (ví dụ `3/4`), không viết phần trăm.

**Calibration hay đồng bộ?** So xe đỗ với xe chạy trên cùng camera:

| Dấu hiệu | Calibration (`calib_step` → `SNS`) | Đồng bộ (`moving_only` → `SNS`/`PRC`) |
| --- | --- | --- |
| Xe đỗ | Lệch | Khớp |
| Xe chạy | Lệch như xe đỗ | Lệch, tăng theo tốc độ |
| Theo thời gian | Bước nhảy từ một frame rồi giữ | Chỉ khi có xe chạy trong khung |

Ghi **số px trung vị** của hai nhóm vào `check_report.md` (0,5° ≈ 9 px ở tâm ảnh, fx = 1000).

## 4. Lịch theo phút (buổi 180′)

Lab **ca chiều 14/12** → hạn nộp LMS (GMT+7): **trước 11:59 ngày 15/12**. Mốc phút 80 (tag `lock-d27`) và phút 135 (khóa bài) tính từ đầu buổi.

| Phút | Chặng | P1 Thịnh | P2 Lâm | P3 Tuấn Anh (Lead) | P4 Hạnh | P5 Hùng |
| --- | --- | --- | --- | --- | --- | --- |
| **0–15** | **T1** Ba nhân chứng | Tạo task `seq01`, mở **frame 0**, báo: track xe đỗ, track xe chạy, nhân chứng nào bất đồng | Tạo task `seq04` | Điền T1 vào `TEAM.md`; `labkit --checkpoint team`; commit + push | Đọc README/RUBRIC phần QC6 & mã gốc | Tạo task `seq02`; bật đồng hồ `docs/lab/timer-lab-27.html` |
| **15–40** | **T2** Sức khỏe track, ngưỡng | Đọc phân bố cả 4 `track_health`, chốt **6 ngưỡng**, mỗi dòng một `# lý do:` có số; push `thresholds.yaml` | Chạy `--health` 4 sequence, push `track_health_01..04.csv` | Tạo task `seq03`; chép `audit_log.csv` từ mẫu | Soát lý do ngưỡng: có con số chưa? | Nhắc giờ; nháp slide 1 (ngưỡng) |
| **40–80** | **T3** Chạy bộ kiểm tra, xác nhận cờ | Mở ảnh `seq01` theo yêu cầu | Chạy `fusion_checks_l2.py` 4 seq; điều phối chọn cờ; điền `checked/correct`; viết `check_report.md` (precision, px xe đỗ/xe chạy) | Ghi `audit_log.csv`, giữ quỹ; mở ảnh `seq03` | Theo dõi cờ để chuẩn bị `qc6.csv` | Mở ảnh `seq02`; nháp slide 2–3 |
| **≈ 75–80** | **Mốc cứng** | | `labkit --checkpoint flags` = 0 lỗi | Commit `khoa nguong day 27` → `git tag lock-d27` → push nhánh + tag | | |
| **80–95** | **T4** Sequence 05 | **Không ai sửa `thresholds.yaml` từ đây** | Chạy **đúng 1 lần** seq05 → `flags_holdout.csv`; `labkit --checkpoint holdout` | Ghi lượt seq05 | Tạo task `seq05`, mở ảnh xác nhận cờ (quỹ còn lại) | Nháp slide 4 |
| **95–135** | **T5** Nguyên nhân, QC6, quyết định | Báo cáo cá nhân | Báo cáo cá nhân | Báo cáo cá nhân; rà `labkit --checkpoint submit`; push cuối | `qc6.csv` (mỗi camera × sequence một dòng) + `decision.md` (đơn vị nhỏ nhất, điều kiện cho mọi Hold/Rework) | `group_report.md` + `present.pdf` (5 slide) |
| **135–180** | **T6** Trình bày 6′ + chất vấn 3′ | Trả lời ngưỡng | Trả lời cờ đúng/sai | Trả lời quỹ lượt | Trả lời quyết định | Trình bày |

Sequence nào chưa kiểm xong đến phút 135: `sync_signature=chua_kiem`, chọn **Hold**, ghi điều kiện kiểm thêm.

## 5. Lệnh chính (P2 chạy, PowerShell)

```powershell
# T2
foreach ($s in "01","02","03","04") { python -m labkit --health "sequence_$s" }
Copy-Item templates\thresholds.yaml ket-qua\thresholds.yaml   # P1 sửa bản này
python -m labkit --checkpoint thresholds

# T3 (sau khi P1 push thresholds.yaml)
foreach ($s in "01","02","03","04") {
  python scripts/fusion_checks_l2.py --seq "data/sequence_$s" --thresholds ket-qua/thresholds.yaml --out "ket-qua/flags_$s.csv"
}
Copy-Item templates\check_report.md ket-qua\
python -m labkit --checkpoint flags

# T4 (chỉ sau tag lock-d27, chạy MỘT lần)
python scripts/fusion_checks_l2.py --seq data/sequence_05 --thresholds ket-qua/thresholds.yaml --out ket-qua/flags_holdout.csv
python -m labkit --checkpoint holdout
```

## 6. Quy ước chung

- **Mỗi file một chủ** (bảng mục 1). Muốn sửa file người khác → nhắn chủ file. Trước khi commit luôn `git pull --rebase`.
- `calib_deg: 0.5` là tiêu chí lô, **không đổi**. Ngưỡng tốt tách đuôi phân bố, không đặt sát trung vị; lý do ghi số, ví dụ `size_cv: 0.05  # lý do: 38/40 track < 0.02, hai track 0.09 và 0.11`.
- Mã nguyên nhân: calib → `SNS`; đồng bộ → `SNS` hoặc `PRC`; box ma → `LBL` hoặc `MDL`; lỗi cuboid/ID khác (size drift, yaw lật, ID swap) → `LBL`.
- Quyết định ở **đơn vị nhỏ nhất**: "cam03 từ frame 8" tốt hơn "Hold cả sequence 02".
- Slide và báo cáo **không dán ảnh dữ liệu**, chỉ bảng/số. Mỗi kết luận trỏ được về một dòng trong file của nhóm.
- **Không commit** `data/`, `.zip`, ảnh, ảnh chụp CVAT, `.env`, mật khẩu. Trước khi push: `git status --short`.
- Ai kẹt CVAT / quyền push / script lỗi thì dán **nguyên thông báo lỗi** lên nhóm ngay.
