# Báo cáo cá nhân Day 22 OMS

- **Họ tên:** Ngọ Đức Trinh
- **MSSV:** `2A202603088`
- **Lớp / Ca:** K5-L2 — Ca sáng (`class-a`), repo `K5-L2-DAY22-Nhom05-OMS`

## Phần việc phụ trách

Hỗ trợ kiểm 10 ảnh sửa prelabel `d22_wa11.jpg`–`d22_wa20.jpg` và hồ sơ QC. Người gán chính và người chốt bản cuối là trưởng nhóm Tạ Đức Thắng.

- So bản `exports/after/oms.xml` với `data/prelabels/work_noisy.xml` trên ảnh gốc, để chắc các lỗi cài sẵn trong prelabel đã được sửa.
- Đọc lại phiếu QC 4 (`qc/qc_form.csv`), review log (`qc/review_log.csv`) và báo cáo nhóm. Chạy lại các lệnh tự kiểm trong [báo cáo nhóm](group_report.md#phân-công-và-lệnh-chạy-lại) trước khi nộp.

## Đóng góp và kiểm chéo

- Kiểm các lỗi lớp `item` bị gán thành `person` trong prelabel: thùng carton S5 ở `d22_wa12.jpg`, túi xách đen S3 ở `d22_wa16.jpg`, balo S3 ở `d22_wa19.jpg`. Cả ba đã thành `item` trong bản after.
- Kiểm hai lỗi khác: seat `S1` không hợp lệ ở `d22_wa11.jpg` đã sửa thành `S3`, và box `person` trùng ghế ở `d22_wa14.jpg` đã bị xóa.
- Ca đã xem cùng trưởng nhóm: `d22_wa15.jpg` (`74ee075b719f8332-b3`). Prelabel gán người nhỏ trên ghế trẻ em S5 là `adult`. Bản after sửa thành `age=child`, bật `can_review=true` và thêm `child_seat` S5 (`74ee075b719f8332-b1`).

## Bằng chứng

- Ảnh `d22_wa11.jpg`, `d22_wa12.jpg`, `d22_wa14.jpg`, `d22_wa15.jpg`, `d22_wa16.jpg`, `d22_wa19.jpg`. Annotation `74ee075b719f8332-b1/b3`.
- [exports/after/oms.xml](../../exports/after/oms.xml), [qc/qc_form.csv](../../qc/qc_form.csv), [qc/review_log.csv](../../qc/review_log.csv) các dòng `wa11`–`wa16`, `wa19`.
