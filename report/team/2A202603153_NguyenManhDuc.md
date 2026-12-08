# Báo cáo cá nhân Day 22 OMS

- **Họ tên:** Nguyễn Mạnh Đức
- **MSSV:** `2A202603153`
- **Lớp / Ca:** K5-L2 — Ca sáng (`class-a`), repo `K5-L2-DAY22-Nhom05-OMS`

## Phần việc phụ trách

Hỗ trợ kiểm OMS trên 10 ảnh vẽ mới `d22_wa01.jpg`–`d22_wa10.jpg` (`prelabel=none`). Người gán chính và người chốt bản cuối là trưởng nhóm Tạ Đức Thắng.

- Đọc lại box `person`, `child_seat`, `item` và các thuộc tính `seat`, `age`, `belt`, `can_review` của bản `exports/after/oms.xml` trên ảnh gốc, theo [docs/GUIDELINE.md](../../docs/GUIDELINE.md) và seat map `zoe_rear_v1`.
- Đối chiếu với mục 1–2 của phiếu QC (`qc/qc_form.csv`): mọi person đều có box, và mọi child_seat, kể cả ghế trống, đều có box.

## Đóng góp và kiểm chéo

- Kiểm các ghế trẻ em trống: `d22_wa06.jpg` và `d22_wa07.jpg` có `child_seat` S3 trống, không gán `person`. `d22_wa09.jpg` có `child_seat` S3 nằm trong vùng tối, cần tăng sáng mới thấy.
- Kiểm `d22_wa10.jpg`: chỉ có hai `item` (thùng carton S3, balo S5), không có người, và không gán nhầm bộ phận cố định của xe là `item`.
- Ca đã xem cùng trưởng nhóm: `d22_wa04.jpg` (`7fceb871ac636a18-b2`). Trẻ ngồi trên `child_seat` S3, nên nhãn `age=child` có căn cứ và bật `can_review=true`. Kết quả này khớp với dòng `R_PENDING` trong `reports/after/issues.csv` và dòng `d22_wa04.jpg` trong review log.

## Bằng chứng

- Ảnh `d22_wa01.jpg`–`d22_wa10.jpg`. Annotation `7fceb871ac636a18-b2` (`wa04`).
- [exports/after/oms.xml](../../exports/after/oms.xml), [qc/qc_form.csv](../../qc/qc_form.csv) mục 1–2, [qc/review_log.csv](../../qc/review_log.csv) dòng `d22_wa04.jpg`.
