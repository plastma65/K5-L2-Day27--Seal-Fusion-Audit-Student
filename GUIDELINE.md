# Guideline kiểm định · Day 27 · Nhóm Seal

Day 26 dùng guideline để **vẽ** cuboid đúng. Day 27 dùng guideline để **phán**: một cuboid, một track hay một camera có lỗi không, lỗi gì, từ frame nào, do đâu. Guideline này là chuẩn chung của nhóm. Mọi cờ (`checked`/`correct`), mọi dòng `audit_log.csv` và mọi quyết định trong `qc6.csv` / `decision.md` phải đối chiếu được với một mục ở đây.

Gặp ca chưa có trong guideline: **không tự quyết một mình**. Báo P1 (Trưởng guideline). Nhóm chốt một cách làm, ghi vào mục **Ca đã chốt** cuối tệp này và vào `ket-qua/check_report.md`.

---

## 0. Ba nhân chứng

Mỗi vật có ba nguồn bằng chứng độc lập:

| Nhân chứng | Nguồn | Sai khi |
| --- | --- | --- |
| **LiDAR** | `lidar/*.pcd` | Hiếm khi sai. Coi là mốc vị trí 3D |
| **Cuboid** | `labels.json` (người/mô hình gán) | Lỗi nhãn: kích thước, hướng, ID, box ma |
| **Ảnh** | camera `cam01`, `cam03`, `cam05` + calibration | Lỗi cảm biến: calibration xoay, lệch đồng bộ thời gian |

Hộp hiện trên ảnh trong CVAT **do CVAT chiếu** từ cuboid 3D qua calibration, không phải do người vẽ. Vì vậy:

- Cuboid **ôm khít điểm LiDAR** nhưng **lệch trên ảnh** thì nhãn đúng. Nghi `SNS`/`PRC` (calibration hoặc đồng bộ). **Không** ghi `LBL`.
- Cuboid **lệch khỏi điểm LiDAR** thì lỗi nhãn (`LBL`), bất kể hình chiếu trên ảnh trông thế nào.
- Phán xét theo thứ tự: **LiDAR, rồi cuboid, rồi ảnh**. Không bao giờ kết luận chỉ từ ảnh.

---

## 1. Chuẩn của một cuboid đúng

Dùng để so khi mở ảnh. Một cuboid vi phạm bất kỳ dòng nào dưới đây là **lỗi nhãn**.

| Hạng mục | Chuẩn | Ngưỡng định lượng (khớp script) |
| --- | --- | --- |
| Lớp | Car (sedan, SUV, MPV, hatchback) | — |
| Kích thước hợp lý | Dài 3,0–6,0 m · rộng 1,4–2,3 m · cao 1,2–2,2 m | `car_size_range` |
| Ôm sát | Ôm thân xe, không tính gương và ăng-ten. Vật bị che một phần: vẽ theo kích thước thật, **không** co theo đám điểm | — |
| Đáy | Chạm mặt đường: `z − h/2 ≈ −1,8 m` | lệch > 0,3 m là lơ lửng hoặc ăn xuống đất |
| Hướng (yaw) | Mũi chỉ về đầu xe. Xe chạy: trùng hướng vận tốc | không quay > `yaw_jump_deg` giữa 2 frame liền nhau |
| Bất biến theo track | Kích thước **không đổi** suốt track. Xe là vật cứng | lệch tương đối > `2 × size_cv` so với trung vị 3 frame đầu |
| Liên tục | Tâm cuboid di chuyển với tốc độ vật lý | ≤ `v_max_car_ms` giữa 2 frame liền nhau (0,1 s) |
| Có điểm hỗ trợ | Có điểm LiDAR thật bên trong (bỏ 0,2 m sát đáy để loại mặt đường) | ≥ `min_points` = 10 điểm, không thiếu ≥ `no_support_frames` frame liên tiếp |
| Một vật = một ID | Một xe ngoài đời giữ một `track_id` từ đầu đến cuối | ID không nhảy sang xe khác |

---

## 2. Danh mục lỗi cuboid và ID (họ `label` / `support`)

Mỗi họ lỗi đi kèm: **dấu hiệu số** (từ `track_health_0N.csv` / `flags_0N.csv`), **cách xác nhận trong CVAT**, **khi nào cờ ĐÚNG / SAI**, **mã gốc**.

### 2.1 `size_plausible`: kích thước ngoài khoảng hợp lý

- **Dấu hiệu số:** `value` dạng `l=… w=… h=…`, có ít nhất một chiều ngoài `car_size_range`. Trong `track_health`, `l_mean` bất thường so với các track khác.
- **Xác nhận (CVAT):** soi **ba hình chiếu** (trên, hông, trước). So chiều bị lệch với đám điểm LiDAR.
- **Cờ ĐÚNG** khi cuboid to hoặc nhỏ hơn rõ rệt so với đám điểm của **chính** xe đó: ôm cả xe bên cạnh, cụt mất nửa thân, hoặc cao gấp đôi.
- **Cờ SAI** khi xe thật sự lớn (van, xe bán tải dài > 6 m) và cuboid vẫn ôm khít điểm. Ghi `finding` = "xe thật lớn, cuboid khớp điểm", rồi cân nhắc nới `car_size_range` (phải ghi lý do có số).
- **Mã gốc:** `LBL`.

### 2.2 `size_drift`: kích thước trôi trong track

- **Dấu hiệu số:** `value` = `% vs first frames`. `size_cv` trong `track_health` nằm ở đuôi phân bố.
- **Cách script đo:** mốc = **trung vị 3 frame đầu** của track. Cờ bật khi một chiều lệch > `2 × size_cv` so với mốc.
- **Xác nhận:** mở **1 frame trong khoảng cờ** và **1 frame ngoài khoảng** trên cùng track (tối đa 3 lượt/track). So độ ôm.
- **Cờ ĐÚNG** khi cuboid đổi kích thước trong khi đám điểm của xe vẫn như cũ.
- **Cờ SAI** khi chính 3 frame đầu bị vẽ sai, nên mốc sai và cờ rơi vào đoạn **đúng**. Khi đó ghi `correct=no`, và `finding` phải nêu **đoạn sai thật** (ví dụ "sai ở frame 0–2, mốc lệch").
- **Lưu ý:** xe bị che dần **không** được co cuboid (xem mục 1, Ôm sát). Cuboid co theo đám điểm vẫn là lỗi nhãn.
- **Mã gốc:** `LBL`.

### 2.3 `yaw_flip`: hướng lật

- **Dấu hiệu số:** `max_yaw_jump_deg` gần 180° trong `track_health`. Cờ có khoảng frame từ lần lật thứ nhất đến trước lần lật lại.
- **Xác nhận:** nhìn hình chiếu **trên (top view)**. Mũi cuboid có chỉ ngược hướng chạy không? Với xe chạy, so với hướng dịch chuyển của tâm qua các frame.
- **Cờ ĐÚNG** khi hướng quay ≈ 180° trong 0,1 s. Không xe thật nào quay đầu nhanh như vậy.
- **Cờ SAI** khi xe đỗ có hình gần vuông, nhìn từ trên khó phân biệt đầu và đuôi, nhưng hai yaw đều khớp điểm và xe không đổi hướng thật. Trường hợp này ghi vào **Ca đã chốt**.
- **Lưu ý:** lật 180° **không** làm đổi độ ôm trên ảnh (hộp đối xứng). Phải xem **top view**, đừng chỉ nhìn ảnh camera.
- **Mã gốc:** `LBL`.

### 2.4 `implied_speed`: tốc độ ngầm vô lý (thường là nhảy ID)

- **Dấu hiệu số:** `value` = `… m/s` > `v_max_car_ms`. Khoảng cờ là cặp frame `(k, k+1)`.
- **Xác nhận:** mở frame `k` và `k+1`. Kiểm tra `track_id` có nhảy sang xe khác không.
- **ID swap điển hình:** **hai** track cùng bật cờ ở **cùng** cặp frame, vì hai ID đổi cho nhau. Ghi cả hai `track_id` trong `finding`, nhưng chỉ tốn lượt cho track nào thực sự mở ảnh.
- **Cờ ĐÚNG** khi cuboid frame `k+1` nằm trên một xe khác, hoặc nhảy cóc vô lý.
- **Cờ SAI** khi timestamp bị thiếu frame (`dt` lớn bất thường), hoặc xe thật chạy nhanh trên cao tốc mà ngưỡng đặt quá chặt.
- **Mã gốc:** `LBL`.

### 2.5 `no_support`: box không có điểm LiDAR (box ma, ghost)

- **Dấu hiệu số:** `< 10 pts` trong ≥ `no_support_frames` frame liên tiếp.
- **Xác nhận (quan trọng nhất):** nhìn **cả LiDAR lẫn ảnh**.

| LiDAR trong box | Ảnh camera | Kết luận | Cờ | Mã |
| --- | --- | --- | --- | --- |
| Không có điểm | Không có xe | **Box ma** | ĐÚNG | `LBL` hoặc `MDL` |
| Rất ít điểm | Có xe, ở xa (> 40 m) hoặc bị che | Vật thật, thiếu điểm do khoảng cách hoặc che khuất | SAI | — |
| Không có điểm | Có xe, nhưng lệch sang vị trí khác | Cuboid đặt sai chỗ | ĐÚNG | `LBL` |
| Có điểm ở **ngay cạnh** box | Có xe | Box trượt khỏi xe (lệch vị trí) | ĐÚNG | `LBL` |

- **Mã gốc:** box ma ghi `LBL` hoặc `MDL` (rubric chấp nhận cả hai). Nhóm thống nhất ghi **`MDL`** khi box ma xuất hiện ≥ 3 frame liên tiếp, có hình dạng chuẩn và không có vật thật gần đó (dấu hiệu của mô hình tiền gán nhãn). Các trường hợp còn lại ghi `LBL`.

### 2.6 Lỗi không có luật sẵn (nhánh B, hoặc phát hiện khi mở ảnh)

| Lỗi | Dấu hiệu | Mã |
| --- | --- | --- |
| Lơ lửng / ăn xuống đất | đáy `z − h/2` lệch khỏi −1,8 m quá 0,3 m (`rule_template`) | `LBL` |
| Hướng ngược vận tốc | xe chạy nhưng yaw lệch > 90° so với `atan2(Δy, Δx)` | `LBL` |
| Thiếu nhãn (miss) | Thấy xe rõ trên ảnh và LiDAR (≥ 10 điểm, ≤ 40 m) nhưng không có cuboid | `LBL` |
| Mất track giữa chừng | Track đứt rồi xe xuất hiện lại với ID mới | `LBL` |

Phát hiện ngoài luật **vẫn** ghi vào `audit_log.csv` (lượt đã tốn) và nêu trong `check_report.md`. Không thêm dòng vào `flags_0N.csv`, vì file đó chỉ chứa cờ do script sinh ra.

---

## 3. Lỗi hợp nhất camera–LiDAR (họ `calib` / `sync`)

Cả hai đều làm hộp chiếu lệch khỏi xe trên ảnh. **Điều kiện tiên quyết:** cuboid phải ôm khít LiDAR (mục 0). Nếu không, đó là lỗi nhãn.

### 3.1 Cách tách: so xe đỗ với xe chạy trên **cùng** camera và **cùng** frame

| Dấu hiệu | Calibration (`calib_step`) | Đồng bộ (`moving_only`) |
| --- | --- | --- |
| Xe đỗ | Lệch | **Khớp** |
| Xe chạy | Lệch **như xe đỗ** | Lệch, **tăng theo tốc độ** |
| Hướng lệch | Mọi hộp dời cùng chiều, cùng cỡ | Hộp tụt lại sau (hoặc vượt trước) theo hướng chạy |
| Theo thời gian | **Bước nhảy** từ frame F rồi giữ nguyên | Chỉ khi trong khung có xe chạy |
| Phạm vi | **Một camera** (giá camera bị xoay) | Thường một camera (độ trễ của camera đó) |
| Mã | `SNS` | `SNS` hoặc `PRC` |

### 3.2 Số tham chiếu để phán

- Đổi px sang độ: `deg = atan(px / fx)`, với fx = 1000. Ví dụ **0,5° ≈ 9 px** và 0,8° ≈ 14 px ở tâm ảnh.
- Lệch đồng bộ: `Δpx ≈ fx · v · Δt / Z`. Ví dụ xe 10 m/s, lệch 0,1 s, cách 20 m cho Δpx ≈ 50 px. Xe đỗ (v ≈ 0) thì Δpx ≈ 0.
- **Xe chạy** theo định nghĩa của script là track có tốc độ trung vị > `moving_speed_ms`. Track đỗ bị rung nhãn có thể bị xếp nhầm là "chạy". Kiểm `speed_ms` trong `track_health` trước khi dùng track làm nhân chứng.

### 3.3 Khi nào cờ ĐÚNG / SAI

- **`calib_step` ĐÚNG:** trên camera và frame được báo, **ít nhất 2 xe đỗ** cùng lệch, cùng chiều, cùng cỡ (± vài px), trong khi trên **camera khác cùng frame** hộp khớp.
- **`calib_step` SAI:**
  - Lệch chỉ ở xe **gần mép ảnh**: CVAT bỏ qua méo ống kính, nên mép ảnh lệch thêm. Đây không phải lỗi.
  - Residual lớn vì ghép nhầm detection: bãi xe dày, tâm hộp khớp với xe bên cạnh trong `match_gate_px` = 120 px.
  - Toàn bộ lệch do một track sai nhãn kéo trung vị (chỉ xảy ra khi khung có rất ít xe).
- **`moving_only` ĐÚNG:** xe đỗ khớp (< 9 px), xe chạy lệch **theo hướng chạy**, và xe nhanh hơn lệch nhiều hơn.
- **`moving_only` SAI:** "xe chạy" thực ra là xe đỗ có nhãn rung, hoặc xe chạy có cuboid sai vị trí (khi đó là `LBL`, phải xem LiDAR).
- **Bắt buộc ghi số:** `check_report.md` có **px trung vị xe đỗ** và **px trung vị xe chạy** cho từng camera bị cờ. Thiếu số là thiếu bằng chứng.

### 3.4 Xác định frame bắt đầu (`calib_step_frame`)

Frame đầu tiên của khoảng cờ là **ứng viên**. Nếu còn quỹ, mở **frame F−1** và **frame F** trên cùng camera để xác nhận bước nhảy. Nếu không mở, ghi rõ trong `qc6.csv` là theo script.

---

## 4. Quy tắc mở ảnh (quỹ 30 lượt)

**Chạy script không tốn lượt. Mở ảnh tốn lượt.** Một lượt là một bộ `(sequence, frame, camera)` **mới**, gắn với một `track_id`. Xem lại ảnh đã mở không tốn thêm.

| Giới hạn | Số |
| --- | --- |
| Cả nhóm | ≤ 30 (seq01–04 mỗi sequence 6 lượt, giữ 6 lượt cho seq05) |
| Mỗi sequence | ≤ 10 |
| Mỗi track | ≤ 3 |

### 4.1 Thứ tự ưu tiên khi chọn cờ để mở

1. **Mỗi luật có cờ: ≤ 3 cờ** cần xem (hoặc tất cả nếu ít hơn). Chọn cờ đa dạng: khác track, khác camera, khác sequence.
2. Một lượt nên **phục vụ nhiều cờ**: chọn frame và camera có **cả xe đỗ lẫn xe chạy**, để một lượt vừa xác nhận `calib_step` vừa xác nhận `moving_only`.
3. Ưu tiên cờ có **giá trị sát ngưỡng**, vì đó là nơi dễ sai nhất và dữ liệu cho precision có ích nhất. Cờ có giá trị cực lớn gần như chắc đúng.
4. Với lỗi theo track (`size_drift`, `yaw_flip`, `implied_speed`), chọn camera **thấy xe rõ nhất** (gần, không bị cắt mép).
5. **Không** mở ảnh để "đi dạo". Mỗi lượt phải trả lời được: *cờ nào, nghi gì, mong thấy gì*.

### 4.2 Mẫu báo một lượt (gửi P3)

```text
seq | frame | track | cam | P? | lý do mở | thấy gì
03  | 12    | 7     | cam05 | P3 | calib_step cam05 12-19, 0.71 deg | 3 xe đỗ cùng lệch trái ~13 px, cam01 khớp -> calib đúng
```

- `reason`: tên luật + giá trị cờ.
- `finding`: điều **thấy được**, có số nếu được, và kết luận đúng hoặc sai.
- Chỉ **P3** ghi vào `ket-qua/audit_log.csv`. Sau đó **P2** điền `checked=yes`, `correct=yes|no` vào dòng cờ.

---

## 5. Quy tắc đặt ngưỡng (`ket-qua/thresholds.yaml`, P1)

- Nhìn phân bố trên **cả bốn** `track_health_01..04.csv` trước khi chọn.
- Ngưỡng tốt **tách đuôi phân bố**. Không đặt sát trung vị, vì như vậy cờ sai tràn lan.
- Mỗi dòng có `# lý do:` **kèm con số**, ví dụ `size_cv: 0.05  # lý do: 38/40 track < 0.02, hai track 0.09 và 0.11`.
- `calib_deg: 0.5` là **tiêu chí lô, không đổi**.

| Ngưỡng | Lấy lý do từ |
| --- | --- |
| `calib_min_frames` | Bao nhiêu frame liên tiếp thì loại được nhiễu một frame (sequence 20 frame) |
| `moving_px` | Khoảng cách giữa `median_residual_px` của track chạy và track đỗ ở các camera sạch |
| `moving_speed_ms` | Khoảng trống trong phân bố `speed_ms` giữa nhóm ≈ 0 và nhóm chạy |
| `size_cv` | Đuôi phân bố `size_cv`. Cờ bật ở `2 × size_cv` |
| `yaw_jump_deg` | `max_yaw_jump_deg`: track bình thường < vài độ, track lật ≈ 180° |
| `v_max_car_ms` | `speed_ms` lớn nhất hợp lý so với giá trị nhảy vọt |
| `no_support_frames` | Box ma kéo dài bao lâu so với một frame bị che ngắn |

- Sequence **không có cờ nào** vẫn phải được nhắc trong `check_report.md`: ngưỡng có đang quá lỏng không?
- Sau tag `lock-d27` (phút 80): **không ai sửa `thresholds.yaml`**. `sequence_05` chạy **đúng một lần**.

---

## 6. Phán quyết: Release / Hold / Rework

| Quyết định | Khi nào |
| --- | --- |
| **Release** | Số đo trong ngưỡng **và** mọi lượt mở ảnh không thấy lỗi |
| **Hold** | Có dấu hiệu số nhưng chưa đủ bằng chứng (chưa mở ảnh, hoặc mở rồi vẫn mơ hồ). **Phải** ghi điều kiện kiểm thêm |
| **Rework** | Lỗi đã xác nhận bằng ít nhất 1 lượt mở ảnh có `correct=yes`. **Phải** ghi mã gốc và điều kiện mở lại |

- **Đơn vị nhỏ nhất đúng:** "cam03 seq02 từ frame 8" tốt hơn "Hold cả seq02". Lỗi track thì quyết định cho track đó, không cho cả camera.
- Mỗi kết luận phải trỏ được về **một dòng** trong `audit_log.csv`, `flags_0N.csv` hoặc `track_health_0N.csv`, và có **một con số**.
- Sequence chưa kiểm xong đến phút 135: `sync_signature=chua_kiem`, chọn **Hold**, ghi `condition`.
- Precision ghi dạng **đúng/đã xem** (ví dụ `3/4`), không viết phần trăm.

### Bảng mã nguyên nhân gốc

| Họ lỗi | Mã |
| --- | --- |
| Calibration (giá camera xoay) | `SNS` |
| Lệch đồng bộ thời gian | `SNS` hoặc `PRC` |
| Box ma (ghost) | `LBL` hoặc `MDL` |
| Size drift, size sai, yaw lật, ID swap, lơ lửng, thiếu nhãn | `LBL` |

---

## 7. Điều cấm

- Không kết luận lỗi nhãn chỉ từ ảnh camera (mục 0).
- Không sửa nhãn trong CVAT để "cho khớp". Nhóm là đội **kiểm định**, không phải đội gán nhãn.
- Không suy ra bản sạch từ nguồn khác. Thấy thư mục `coach/` thì dừng lại và báo coach.
- Không đưa ảnh dữ liệu vào AI. Không dán ảnh vào slide hay báo cáo, chỉ dùng bảng và số.
- Không tự ghi `audit_log.csv` (trừ P3). Không tự sửa `thresholds.yaml` (trừ P1, và chỉ trước tag).

---

## Ca đã chốt

Nhóm ghi bổ sung tại đây khi gặp ca mới (ngày, người chốt, quyết định, lý do có số).

| # | Ca | Quyết định | Lý do | Người chốt |
| --: | --- | --- | --- | --- |
| 1 | Vệt điểm thưa sau đuôi xe chạy (seq02 track 7, Hùng thấy ~0,7–0,8 m) | **Không phải lỗi.** Cuboid ôm phần điểm dày của thân xe, **không** kéo dài để ôm vệt. Không tính là `size_plausible`/`size_drift`, không ghi `LBL` | Nhòe do LiDAR quét trong lúc xe chạy: vệt dài tối đa ≈ v × 0,1 s. Track 7 chạy 13,1 m/s (11,9–13,6), nên vệt ≤ 1,3 m. Số điểm sau đuôi trong 1,5 m đo được ở f0/f5/f10/f15: 114/50/130/104, xa nhất 1,28–1,49 m. Xe đỗ không có vệt này. Vệt nằm ở **LiDAR**, không làm hộp chiếu lên ảnh bị lệch | P1 Thịnh |
| 2 | | | | |
