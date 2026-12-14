# Báo cáo cá nhân — DoanTungLam-2A202603227

Sao chép mẫu này thành tệp riêng cho từng thành viên trong `report/team/` theo quy tắc `<MSSV>_<HoTen>.md` (không dấu, không khoảng trắng).

Ví dụ: `report/team/2A20260001_NguyenVanAn.md`.

## 1. Thông tin thành viên

- Họ tên: Doãn Tùng Lâm
- MSSV: 2A202603227
- Email: doantunglam.work@gmail.com
- Bí danh & vai trò trong nhóm: P2, Người chạy lệnh (giữ máy CVAT `sequence_04`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: TODO (ngưỡng do P1 chốt; ghi phần bạn góp ý nếu có).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): seq04 / frame 0 / track 5 / cam05: `size_plausible` báo l = 9,5 m, hộp dài bất thường so với thân xe, cờ đúng (lỗi nhãn, `LBL`). Thêm seq04 / frame 6 / track 90 / cam01: `no_support`, hộp không ôm vật thật (box ma), cờ đúng.
- Một lần đổi ý khi thấy số liệu mới: TODO (chỉ bạn biết).
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so xe đỗ với xe chạy trên cùng camera. Seq01 cam03 f8–19: xe đỗ 18,7 px, xe chạy 20,5 px (cùng lệch, bước nhảy từ f8) là calibration. Seq03 cam05 f0–7: xe đỗ 2,0 px, xe chạy 13,6 px (chỉ xe chạy lệch) là đồng bộ.

## 3. Bằng chứng

- `ket-qua/track_health_01..04.csv` (41 track), `ket-qua/flags_01..04.csv` (10 cờ: seq01 2, seq02 0, seq03 6, seq04 2), `ket-qua/check_report.md` (bảng px xe đỗ / xe chạy). Commit `d9054c8`.
- TODO: cột `checked`/`correct` trong `flags_0N.csv` sau khi nhóm xem ảnh.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: TODO (tự viết)
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: TODO (tự viết)
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: TODO (tự viết)
