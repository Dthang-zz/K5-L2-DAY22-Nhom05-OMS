# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Ca học và gói đề:** Ca sáng (`class-a`), sử dụng gói `class-a-student.zip` gồm 20 ảnh bài làm `d22_wa01.jpg`–`d22_wa20.jpg` (kích thước `960×640`, nguồn `SVIRO`, `source_revision=zoe_RGB_wholeImage`, `capture_kind=synthetic`, đối chiếu SHA-256 qua `qc/pack_manifest.jsonl`), trong đó `wa01`–`wa10` vẽ mới (`prelabel=none`), `wa11`–`wa20` sửa từ `data/prelabels/work_noisy.xml` (`prelabel=noisy`), và 8 ảnh yêu cầu Pose (`wa01, wa03, wa04, wa05, wa08, wa09, wa13, wa20`).
- **Giấy phép dữ liệu:** SVIRO / DFKI theo giấy phép **CC BY-NC-SA 4.0** ([data/licenses/SVIRO.md](../../data/licenses/SVIRO.md) và [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md)); toàn bộ ảnh gốc, prelabel và cấu hình CVAT cục bộ được giữ ngoài commit Git public.
- **Seat map áp dụng:** [config/seat_maps/zoe_rear.json](../../config/seat_maps/zoe_rear.json) (`zoe_rear_v1`, camera nhìn hàng ghế sau Renault Zoe):
  - `S1` (ghế lái) và `S2` (ghế phụ): `not_present` (không quan sát được, tuyệt đối không gán).
  - `S3`: ghế bên trái ảnh (`observable`).
  - `S4`: ghế giữa băng sau (`observable`, không có người ngồi trong bộ ảnh này; được dùng khi gán đồ vật nằm ở khoảng giữa băng sau).
  - `S5`: ghế bên phải ảnh (`observable`).

## Before/after và ca khó

- **So sánh Before/After (`reports/compare/compare.json`):**
  - **Before (`exports/before/`):** `20` ảnh OMS (`42` boxes), `8` ảnh Pose (`10` skeletons), **`1 ERROR`** (`E_POSE_GEOM` trên `d22_wa03.jpg` `9a8d59567e9aa209-p2`, điểm `16` tại `y=640.64 > 640`), `8 REVIEW` (`R_PENDING`).
  - **After (`exports/after/`):** `20` ảnh OMS (`42` boxes), `8` ảnh Pose (`9` skeletons), **`0 ERROR`**, `8 REVIEW` (đều là `R_PENDING` hợp lệ trên 8 box trẻ em đã bật `can_review=true`).
- **Các ca sai lỗi và bất đồng chính đã xử lý giữa lượt sửa và review:**
  - **Lỗi prelabel trong `work_noisy.xml` (`wa11`–`wa16`):** sửa `d22_wa11.jpg` (`b1` sai `seat=S1` -> `S3`, bổ sung `person` `S5` bị thiếu `b2`), `d22_wa12.jpg` (thêm `belt=unknown` cho `S3`, đổi hộp carton `S5` từ `person` -> `item`), `d22_wa13.jpg` (bổ sung `person` trẻ `S3` bị thiếu `b1` và `item` túi đen `S4` `b2` khuất sau túi hồng `S5`), `d22_wa14.jpg` (xóa box `person` trùng lặp gây `R_DUP_SEAT`), `d22_wa15.jpg` (đổi trẻ `S5` `b3` từ `adult` -> `child` kèm `can_review=true` và bổ sung `child_seat` `S5` `b1`), `d22_wa16.jpg` (tăng sáng vùng tối `S3`, thay `person` giả thành `item` túi xách đen).
  - **Sửa sót box & biên box (`wa17`–`wa20`):** bổ sung 3 box trẻ em bị sót tại `d22_wa17.jpg` (`S3`), `d22_wa18.jpg` (`S3`), `d22_wa20.jpg` (`S5`, mở rộng `xbr` từ `862` -> `895` ở bản `after` để ôm trọn mũi giày phải), mở rộng `xbr` của `person` `S5` ở `d22_wa19.jpg` (`931` -> `944`), và bật `occluded=true` cho các `child_seat` chạm mép dưới.
  - **Sửa Pose (`wa01, wa03, wa04, wa08, wa09, wa13, wa20`):** sửa `seat` từ `S3` -> `S5` cho người ngồi phải ảnh tại `d22_wa03.jpg` (`p1`) và `d22_wa09.jpg` (`p1`); chuyển các điểm cổ chân bị cắt ở đáy ảnh (`16, 17` ở `wa01, wa03, wa08, wa09`) và điểm tay bị che/đặt nhầm (`8, 10` ở `wa09`) sang `outside`; chỉnh lại khớp tay/vai/hông tại `wa03 (p2)`, `wa04`, `wa08 (S3)`, `wa13`, `wa20`.
- **Trường hợp Pose chưa đủ scope kèm bằng chứng:**
  - **`d22_wa05.jpg` (`ccd364e53932983f-p1`, `seat=S3`):** Khi tăng sáng ảnh gốc vẫn xác nhận phần đầu trẻ sơ sinh trong nôi chìm hoàn toàn trong vùng bóng tối sâu của thành nôi, không nhìn thấy các mốc đầu `1–5` (chỉ thấy vùng thân dưới/chân hắt nắng). Ở bản `before`, skeleton vẽ thử bị `OUT_OF_SCOPE` (toàn bộ `1..5` là `outside`) và nhầm chiều trái/phải ảnh; sang bản `after`, nhóm quyết định **gỡ skeleton `OUT_OF_SCOPE` khỏi `exports/after/pose.xml`** theo [docs/GUIDELINE.md](../../docs/GUIDELINE.md#pose-17) và **giữ nguyên box `person` (`ccd364e53932983f-b2`, `age=child`, `can_review=true`) trong `exports/after/oms.xml`**.
  - **Lưu ý về lượt gán độc lập lần 2:** Toàn bộ nhãn OMS và Pose do Tạ Đức Thắng gán trên CVAT. Nhóm **không** có bản gán độc lập lần 2 tách riêng cho OMS `w08, w11, w13, w15, w17` và Pose `w08, w13, w20`. Thay vào đó, ba thành viên hỗ trợ xem lại nhãn trên ảnh gốc theo phân công trong [TEAM.md](../../TEAM.md): Nguyễn Mạnh Đức xem `wa01`–`wa10`, Đặng Hoàng Gia xem 8 ảnh Pose, Ngọ Đức Trinh xem `wa11`–`wa20` và hồ sơ QC. Những vấn đề tìm được do Thắng chốt vào `exports/after` và ghi vào `qc/review_log.csv`. Cách làm này không thay thế được việc so sánh hai bản gán độc lập, nên nhóm ghi rõ ở đây để Coach đối chiếu.
  - **Before và after:** Các lỗi của prelabel `work_noisy.xml` đã được sửa ngay ở lượt gán đầu, nên `exports/before/oms.xml` đã chứa các sửa đổi này. Trong review log, những mục "fixed" của `wa11`–`wa19` là sửa so với prelabel. Giữa `before` và `after`, OMS chỉ khác ở `d22_wa20.jpg` `693a2f20979fcd5f-b3`. Pose khác ở `wa01, wa03, wa04, wa05, wa08, wa09, wa13, wa20`.

## QC và quyết định bàn giao

- **Phiếu QC 4 và Review Log:** [qc/qc_form.csv](../../qc/qc_form.csv) (đầy đủ 8/8 mục `yes` kèm mã ảnh và annotation UID) và [qc/review_log.csv](../../qc/review_log.csv) (ghi nhận và xử lý 16 ca ảnh).
- **Quyết định đề xuất:** **Release** về mặt chất lượng nhãn. Lưu ý: nhóm thiếu bằng chứng gán độc lập lần 2 (xem mục trên), nên Coach có thể giữ ở mức Hold cho đến khi nhóm bổ sung, theo [RUBRIC.md](../../RUBRIC.md#release-hold-và-rework).
  - **Căn cứ kỹ thuật:** Bản cuối `exports/after/` qua kiểm tra `oms_lab check --fail-on-confirmed-errors` đạt **`0 ERROR`** (`n_images=20`, `n_boxes=42`, `n_poses=9` tất cả đều `IN_SCOPE` và khớp khóa `(image_uid, seat)` với `oms.xml`). Toàn bộ `8` cảnh báo `R_PENDING` đều là box trẻ em hợp lệ đã xác nhận trực quan trên ảnh và bật `can_review=true`. Toàn bộ các box trẻ em, `child_seat` (kể cả ghế trống), `item` và nhãn `belt` đều đã đối chiếu trên ảnh tăng sáng.

## Phân công và lệnh chạy lại

- **Phân công:** Chi tiết trong [TEAM.md](../../TEAM.md). Tạ Đức Thắng (trưởng nhóm) gán toàn bộ OMS và Pose, làm reviewer, phiếu QC, review log và bonus. Nguyễn Mạnh Đức, Đặng Hoàng Gia và Ngọ Đức Trinh hỗ trợ xem lại nhãn và hồ sơ. Báo cáo cá nhân: [2A202603163_TaDucThang.md](2A202603163_TaDucThang.md), [2A202603153_NguyenManhDuc.md](2A202603153_NguyenManhDuc.md), [2A202603065_DangHoangGia.md](2A202603065_DangHoangGia.md), [2A202603088_NgoDucTrinh.md](2A202603088_NgoDucTrinh.md).
- **Mã & thí nghiệm Bonus:** Xem [src/README.md](../../src/README.md) và [src/oms_qc_audit.py](../../src/oms_qc_audit.py) (kiểm chéo Pose↔OMS, phát hiện 4/4 cảnh tối `wa05, wa09, wa12, wa16` và đối chiếu diff Before/After).
- **Ghi nhận hỗ trợ AI ([RULES.md](../../RULES.md)):** Có sử dụng trợ lý AI để hỗ trợ viết script tạo task CVAT, kiểm tra chéo XML, đề xuất sửa lỗi khung/khớp và xây dựng công cụ bonus trong `src/`; người làm bài đã kiểm chứng lại toàn bộ nhãn trên từng ảnh.
- **Lệnh chạy lại để chuẩn hóa, kiểm tra, xóa metadata, kiểm bài nộp và chạy bonus (PowerShell từ gốc repo):**

```powershell
.\.venv\Scripts\python.exe -m pytest tests src
.\.venv\Scripts\python.exe -m oms_lab preflight --config config/lab.yaml
.\.venv\Scripts\python.exe -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
.\.venv\Scripts\python.exe -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
.\.venv\Scripts\python.exe -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
.\.venv\Scripts\python.exe -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
.\.venv\Scripts\python.exe -m oms_lab compare --before reports/before --after reports/after --out reports/compare
.\.venv\Scripts\python.exe src/oms_qc_audit.py --before exports/before --after exports/after --manifest qc/pack_manifest.jsonl --images-dir data/images --out reports/bonus_audit.json
.\.venv\Scripts\python.exe -m oms_lab strip-metadata
.\.venv\Scripts\python.exe -m oms_lab verify-submission
```
