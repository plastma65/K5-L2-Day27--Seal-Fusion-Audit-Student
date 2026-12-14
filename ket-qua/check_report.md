# Bảng đúng/sai của bộ kiểm tra · Day 27

| Luật | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| calib_step | 01 | 1 (cam03, f8–19) | | | | | |
| moving_only | 03 | 1 (cam05, f0–9) | 1 | 1 | 0 | 1/1 | audit: seq03 f3, f11 cam05; cam03 đối chứng khớp |
| size_plausible | 04 | 1 (track 5) | 1 | 1 | 0 | 1/1 | seq04 t5 f0 cam05: hộp dài bất thường so với thân xe (l=9,5 m) |
| size_drift | 01, 03 | 3 (01 t3; 03 t4, t6) | 2 | 2 | 0 | 2/2 (seq03); seq01 t3 chưa xem | 03 t4/t6 chỉ 1%, là hệ quả của ID switch, không phải trôi kích thước |
| implied_speed | 03 | 2 (t4, t6, f11–12) | 2 | 2 | 0 | 2/2 | ID 4 và 6 đổi chỗ ở f12 (LBL) |
| no_support | 04 | 1 (track 90, f4–11) | 1 | 1 | 0 | 1/1 | seq04 t90 f6 cam01: hộp không ôm vật thật (box ma) |

Sequence sạch (nếu có) và ngưỡng đã chỉnh vì nó: sequence_02 không có cờ nào. Độ lệch trung vị mọi camera 1,5–3,1 px (xe đỗ và xe chạy), thấp hơn nhiều so với 6 px của `moving_px` và 9 px của 0,5°; chưa thấy dấu hiệu ngưỡng quá lỏng. (TODO: xác nhận bằng ≥1 lượt xem nếu còn quỹ.)

Phân biệt đồng bộ và calibration (trung vị px của residual hình chiếu, tính bằng script, chưa tốn lượt):

- **Calibration, seq 01 cam03, f8–19:** xe đỗ 18,7 px và xe chạy 20,5 px (trước f8: 1,4 và 2,9 px). Cả hai nhóm lệch như nhau, bước nhảy giữ nguyên từ f8; cờ calib_step 1,10°.
- **Đồng bộ, seq 03 cam05, f0–9:** xe đỗ 2,0 px, xe chạy 13,6 px (f0–7); cả đoạn f0–19 xe chạy 9,6 px so với xe đỗ 2,1 px. Chỉ xe chạy lệch nên là đồng bộ, không phải calibration.
- Các camera còn lại: xe đỗ và xe chạy đều 1,4–3,3 px.

Nhánh C: recall = … / … (mẫu số = số lỗi nhóm đã xác nhận; đây là ước lượng).

Ghi chú: luật `yaw_flip` (seq03 track 2, f6–9) có trong cờ nhưng không có dòng ở bảng trên; đã xem 1/1 (đúng so với chính track, chưa chắc đầu xe thật). calib_step, size_plausible và no_support chưa xem trong CVAT.

Cảnh báo seq02: P5 thấy xe chạy track 8 trên cam05 f10 có khung chiếu rơi xuống mặt đường trống (nghi lệch đồng bộ) dù script đo 4,6 px và không có cờ; ngưỡng seq02 có thể quá lỏng, cần xem thêm frame/camera.
