# Báo cáo cá nhân Day 22 OMS

- **Họ tên:** Tạ Đức Thắng
- **MSSV:** `2A202603163`
- **Lớp / Ca:** K5-L2 — Ca sáng (`class-a`), repo `K5-L2-DAY22-Nhom05-OMS`

## Phần việc phụ trách

Trưởng nhóm, đồng thời là người gán và reviewer chính trên toàn bộ dữ liệu ca sáng (`d22_wa01.jpg`–`d22_wa20.jpg`). Nguyễn Mạnh Đức, Đặng Hoàng Gia và Ngọ Đức Trinh hỗ trợ xem lại nhãn và hồ sơ theo [TEAM.md](../../TEAM.md). Các việc tôi làm:
- Thiết lập môi trường Python `.venv`, cài đặt gói `class-a-student.zip`, đối chiếu 4 ảnh calibration (`d22_c01`–`d22_c04`) và khởi tạo 2 task CVAT (`class-a-Nhom05-OMS` có 4 job, `class-a-Nhom05-Pose` có 2 job).
- Gán nhãn trực tiếp trên CVAT cho Job 79 OMS (`d22_wa16`–`d22_wa20`) và cả 2 job Pose 17 (`Job 80`: `d22_wa01, wa03, wa04, wa05`; `Job 81`: `d22_wa08, wa09, wa13, wa20`); đồng thời kiểm tra và sửa chéo toàn bộ 20 ảnh OMS (gồm Job 76–78 vẽ mới `wa01–wa10` và sửa prelabel `work_noisy.xml` ở `wa11–wa15`).
- Xuất XML hai lượt `before`/`after`, chạy checker `oms_lab`, điền phiếu QC 4 (`qc/qc_form.csv`), nhật ký review (`qc/review_log.csv`) và hoàn thiện báo cáo.

## Đóng góp và kiểm chéo

- **Xử lý lỗi prelabel & sót đối tượng (OMS):** Phát hiện và bổ sung các box trẻ em bị thiếu trong `child_seat` tại `d22_wa05.jpg`, `d22_wa13.jpg`, `d22_wa17.jpg`, `d22_wa18.jpg`, `d22_wa20.jpg`; sửa `d22_wa11.jpg` (`S1` → `S3`, bổ sung `person` `S5`), `d22_wa12.jpg` (bổ sung `belt=unknown`, đổi hộp carton `S5` sang `item`), `d22_wa14.jpg` (xóa box `person` trùng gây `R_DUP_SEAT`), `d22_wa15.jpg` (đổi trẻ `S5` từ `adult` → `child` + `can_review=true`, bổ sung `child_seat` `S5`), `d22_wa16.jpg` (tăng sáng vùng tối `S3`, gán `item` túi đen).
- **Ca tiêu biểu đã giải quyết (`d22_wa03.jpg` & `d22_wa05.jpg` Pose):**
  - Tại `d22_wa03.jpg`, bản `before` phát hiện `1 ERROR` (`E_POSE_GEOM`: điểm `16` ở `y=640.64 > 640` ở người `S3`) và gán nhầm `seat=S3` cho người ngồi `S5`. Đã sửa lại `seat=S5` cho `p1`, chuyển các điểm cổ chân `16, 17` bị cắt ở đáy sang `outside`, bổ sung khớp tay trái `9, 11` cho `p2` → đạt `0 ERROR`, cả hai đều `IN_SCOPE`.
  - Tại `d22_wa05.jpg`, ảnh gốc quá tối khiến đầu trẻ sơ sinh chìm hoàn toàn trong bóng tối của thành nôi; sau khi tăng sáng xác nhận không đủ căn cứ định vị mốc đầu `1–5` (`OUT_OF_SCOPE`) nên đã gỡ skeleton khỏi `exports/after/pose.xml`, đồng thời giữ nguyên box `person` (`ccd364e53932983f-b2`, `can_review=true`) trong `oms.xml`.

- **Phần bonus (`src/`):** Xây dựng công cụ kiểm chéo OMS–Pose, đo độ sáng theo vùng ghế và so sánh Before/After tại [oms_qc_audit.py](../../src/oms_qc_audit.py) kèm unit test tại [test_oms_qc_audit.py](../../src/test_oms_qc_audit.py) và phân tích thí nghiệm tại [src/README.md](../../src/README.md).

## Bằng chứng

- Ảnh và mã annotation liên quan: `d22_wa01.jpg`–`d22_wa20.jpg`, đặc biệt `9a8d59567e9aa209-p1/p2` (`d22_wa03.jpg`), `ccd364e53932983f-b2` (`d22_wa05.jpg`), `865da63d190cf090-b1/b2` (`d22_wa11.jpg`), `a227a59d85cedf62-b1/b2` (`d22_wa13.jpg`), `74ee075b719f8332-b1/b3` (`d22_wa15.jpg`), `693a2f20979fcd5f-b3` (`d22_wa20.jpg`).
- Tệp minh chứng trong repo: [exports/before/oms.xml](../../exports/before/oms.xml), [exports/before/pose.xml](../../exports/before/pose.xml), [exports/after/oms.xml](../../exports/after/oms.xml), [exports/after/pose.xml](../../exports/after/pose.xml), [qc/qc_form.csv](../../qc/qc_form.csv), [qc/review_log.csv](../../qc/review_log.csv), và [group_report.md](group_report.md).
