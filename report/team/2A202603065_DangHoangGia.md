# Báo cáo cá nhân Day 22 OMS

- **Họ tên:** Đặng Hoàng Gia
- **MSSV:** `2A202603065`
- **Lớp / Ca:** K5-L2 — Ca sáng (`class-a`), repo `K5-L2-DAY22-Nhom05-OMS`

## Phần việc phụ trách

Hỗ trợ kiểm Pose 17 trên 8 ảnh `pose_required=true`: `wa01, wa03, wa04, wa05, wa08, wa09, wa13, wa20`. Người gán chính và người chốt bản cuối là trưởng nhóm Tạ Đức Thắng.

- Xem lại skeleton của `exports/after/pose.xml` trên ảnh gốc. Kiểm ba điều: ID 1–17 đánh theo phía ảnh (ID chẵn là bên phải ảnh), không theo trái/phải giải phẫu; `seat` của skeleton trùng với box `person` cùng ảnh; điểm bị cắt khỏi khung được đặt `outside`, không để visible ở mép ảnh.

## Đóng góp và kiểm chéo

- Kiểm các cổ chân bị cắt ở đáy ảnh (ID `16`, `17` ở `wa01`, `wa03`, `wa08`, `wa09`) đã chuyển sang `outside` trong bản after. Đây là chỗ bản before bị lỗi `E_POSE_GEOM` ở `d22_wa03.jpg` (`9a8d59567e9aa209-p2`).
- Kiểm `seat` của skeleton người ngồi bên phải ảnh ở `d22_wa03.jpg` và `d22_wa09.jpg`: cả hai là `S5`, khớp box `person` S5.
- Ca đã xem cùng trưởng nhóm: `d22_wa05.jpg` (`ccd364e53932983f`). Đầu trẻ sơ sinh nằm trong vùng tối của nôi, nên không có mốc đầu 1–5 làm căn cứ, chưa đủ scope theo guideline. Nhóm gỡ skeleton khỏi bản after và giữ box `person` `ccd364e53932983f-b2` (`age=child`, `can_review=true`) trong OMS.

## Bằng chứng

- Ảnh `d22_wa03.jpg`, `d22_wa05.jpg`, `d22_wa09.jpg`. Annotation `9a8d59567e9aa209-p1/p2`, `ccd364e53932983f-b2`.
- [exports/before/pose.xml](../../exports/before/pose.xml), [exports/after/pose.xml](../../exports/after/pose.xml), [qc/review_log.csv](../../qc/review_log.csv) các dòng `d22_wa03.jpg`, `d22_wa05.jpg`, `d22_wa09.jpg`.
