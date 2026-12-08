# Mã và thí nghiệm Bonus — `oms_qc_audit.py`

Công cụ kiểm chéo OMS–Pose và thí nghiệm phát hiện vùng ảnh tối trên chính bộ 20 ảnh `class-a` (`d22_wa01.jpg`–`d22_wa20.jpg`).

## 1. Mục tiêu và các rule bổ sung

Checker chuẩn của starter (`oms_lab check`) kiểm tra cấu trúc từng file XML riêng lẻ nhưng chưa tự kiểm tra một số lỗi liên kết và hình học hay gặp khi gán thực tế. [oms_qc_audit.py](oms_qc_audit.py) bổ sung 3 lớp kiểm tra:

1. **Kiểm tra chéo Pose ↔ OMS (`audit_pose_oms_consistency`):**
   - `E_POSE_UNEXPECTED_IMAGE`: Skeleton xuất hiện trên ảnh có `pose_required=false`.
   - `E_POSE_ORPHAN_SEAT`: Skeleton không tìm thấy box `person` tương ứng cùng `(image_uid, seat)` trong `oms.xml`.
   - `E_POSE_OUT_OF_SCOPE` / `R_POSE_UNCERTAIN_SCOPE`: Phát hiện skeleton `OUT_OF_SCOPE` (không có mốc đầu `1..5`) hoặc `UNCERTAIN_SCOPE` (`< 6` điểm `visible`).
   - `R_POSE_LR_ORDER`: Cảnh báo khi điểm bên phải ảnh (ID chẵn `2, 4, 6, 12, 14, 16`) nằm bên trái điểm đối xứng (ID lẻ) quá `8.0 px` — giúp phát hiện lỗi đảo chiều COCO vs quy ước theo ảnh.
   - `R_POSE_MISSING_PERSON`: Cảnh báo khi `person` trong ảnh `pose_required=true` chưa có skeleton tương ứng để reviewer kiểm chứng lại lý do scope.
2. **Đo độ sáng theo vùng ghế (`audit_dark_regions`):**
   - Tính độ sáng trung bình toàn ảnh (`mean_luma`) và riêng nửa `S3` (`x < 0.45W`), nửa `S5` (`x > 0.55W`) trên thang xám `[0, 255]`, gắn cờ khi `mean_luma < 20.0` hoặc `s3_luma < 14.0` hoặc `s5_luma < 14.0`.
3. **So sánh Before / After chi tiết (`diff_before_after`):**
   - Ghép cặp box theo IoU ≥ `0.5`, liệt kê thay đổi biên (`iou < 0.999`) và thuộc tính (`label`, `seat`, `age`, `belt`, `can_review`, `occluded`), cùng biến động số skeleton, đổi `seat` và đổi trạng thái điểm Pose.

## 2. Lệnh chạy lại và test

Chạy từ gốc repository bằng `.venv`:

```powershell
# Chạy unit test cho cả starter và phần bonus (37 tests)
.\.venv\Scripts\python.exe -m pytest tests src

# Chạy thí nghiệm đối chiếu Before -> After và phân tích vùng tối trên 20 ảnh class-a
.\.venv\Scripts\python.exe src/oms_qc_audit.py --before exports/before --after exports/after --manifest qc/pack_manifest.jsonl --images-dir data/images --out reports/bonus_audit.json
```

## 3. Thí nghiệm trên bộ ảnh `class-a`: Cách làm, đối chiếu và giới hạn

- **Cách làm:** Chạy `oms_qc_audit.py` trên cặp XML thực tế `exports/before/` và `exports/after/` cùng 20 ảnh gốc `data/images/d22_wa01.jpg`–`d22_wa20.jpg`. Khi script gắn cờ cảnh báo, người review tăng sáng tạm thời bản xem trước bằng hiệu chỉnh gamma (không sửa JPEG gốc) để đối chiếu lại trực quan với CVAT.
- **Kết quả quan sát được:**
  - **Phát hiện lỗi mà checker chuẩn bỏ lọt ở bản `before` (`1 ERROR`, `4 REVIEW` bổ sung):**
    - Bắt được `E_POSE_OUT_OF_SCOPE` và `3` cảnh báo `R_POSE_LR_ORDER` (đảo ngược `hips`, `knees`, `ankles`) trên `d22_wa05.jpg` (`ccd364e53932983f-p1`) do vùng nôi quá tối.
    - Bắt được `R_POSE_MISSING_PERSON` trên `d22_wa03.jpg` (`9a8d59567e9aa209-b2` tại `S5`) vì skeleton bên phải bị gán nhầm `seat=S3`.
  - **Kết quả sau sửa (`after`):** `0 ERROR`, còn duy nhất `1 REVIEW` (`R_POSE_MISSING_PERSON` ở `d22_wa05.jpg` `ccd364e53932983f-b2` — khớp đúng với quyết định loại skeleton `OUT_OF_SCOPE` đã ghi trong `qc/review_log.csv`).
  - **Khác biệt `before` → `after`:** `oms_modified = 1` (`d22_wa20.jpg` `693a2f20979fcd5f-b3` mở rộng ôm mũi giày, `iou=0.887`), `pose` giảm từ `10` → `9` skeleton, `1` lần đổi `seat` (`wa03` `S3→S5`), `8` lần đổi trạng thái điểm (`outside` cho cổ chân bị cắt đáy và tay/khớp ẩn).
  - **Phân tích độ sáng (`20` ảnh):** Với ngưỡng hiệu chỉnh `mean < 20.0` hoặc vùng `S3/S5 < 14.0`, script khoanh vùng chính xác **4/4 ảnh bóng tối nặng** của bộ `class-a`:
    - `d22_wa05.jpg` (`mean=10.30`, `s3=13.28`, `s5=7.60`, `81.8%` pixel `<15`) — chứa trẻ sơ sinh rất dễ bỏ sót.
    - `d22_wa09.jpg` (`mean=15.83`, `s3=6.41`, `66.0%` pixel `<15`) — chứa `child_seat` trống tối đen bên `S3`.
    - `d22_wa12.jpg` (`mean=12.82`, `s3=6.14`, `75.0%` pixel `<15`) — vùng thân người `S3` khuất tối không thấy dây an toàn.
    - `d22_wa16.jpg` (`mean=15.03`, `s3=9.06`, `69.7%` pixel `<15`) — chứa túi xách đen bên `S3` rất dễ sót.
- **Giới hạn quan sát được:**
  - `R_POSE_LR_ORDER` là heuristic theo chiều x: nếu người ngồi bắt chéo chân mạnh hoặc xoay ngang hoàn toàn, cảnh báo có thể dương tính giả nên bắt buộc người review kiểm lại bằng mắt trên ảnh trước khi sửa.
  - Ngưỡng `mean_luma < 20.0` và `side < 14.0` được hiệu chỉnh trên ảnh render SVIRO (trong đó các ca tương phản cao cục bộ như `d22_wa13.jpg` có `s3_luma=18.21`, `mean=26.19` vẫn đủ thấy bằng mắt nhưng túi đen `S4` khuất sau túi hồng lại cần kiểm trực quan chứ không chỉ dựa vào độ sáng).

## 4. Nguồn tài liệu và công cụ hỗ trợ

- Tái sử dụng các module đọc/chuẩn hóa và IoU sẵn có trong `oms_lab` (`oms_lab.normalize`, `oms_lab.qc`, `oms_lab.match`).
- Thực hiện cùng trợ lý AI lập trình theo quy định trong [RULES.md](../RULES.md#làm-bài-và-liêm-chính); toàn bộ nhãn và bằng chứng đã được kiểm tra lại trực tiếp trên ảnh gốc.
