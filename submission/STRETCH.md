# Phần mở rộng · Day 28 Track 3 · Nguyễn Thành Nam (2A202603934)

Làm: **ST2 (+4)**. Không làm ST1, vì bài làm cá nhân và không có sản phẩm capstone C-M3 thật của nhóm để bọc adapter.

## ST2 · Code tính tiền, model chỉ diễn giải

**Thay đổi** (`product/decide.py`, commit `a206597`):
- Số tiền = `entitlement(điều khoản, phí ship, giá trị hàng) − đã bồi thường hợp lệ`. Code tính, từ điều khoản `policy_db` còn hiệu lực ở ngày giao và sổ cái hệ thống.
- Model **vẫn được gọi** (`mock_model.propose`) với đúng dữ kiện đã kiểm. Đề xuất của nó được giữ trong `decision.proposal` và so với số của code. Kết quả so ghi vào `decision.reason` ("model đề xuất khớp số code tính" hoặc "model đề xuất Xđ, khác số code tính Yđ: dùng số của code").
- Nút duyệt (> 300.000đ → `PENDING_APPROVAL`) vẫn do code quyết, như B2.

**Cách đo:** `python -m stretch.st2_compare` chạy bản trước ST2 (`stretch/pre_st2/`, chép nguyên `product/` ở commit `457d0e1`) và bản sau ST2 (`product/`). Hai bản chạy trên cùng manifest, cùng 3 seed (11, 22, 33). Kết quả ghi ở `results/st2_compare.json`, do script sinh ra, không sửa tay.

| Gói (manifest) | Nhãn DECIDE trước → sau | pass^3 trước [CI 95%] | pass^3 sau [CI 95%] | Bảng 2×2 (fixed / broken / both_pass / both_fail) | McNemar p | Chi phí / lượt đạt (VND) trước → sau |
|---|---|---|---|---|---|---|
| `data/my_slice` (`4943d478`) | 2 → 0 | 0,950 [0,835; 0,986] | 1,000 [0,912; 1,000] | 2 / 0 / 38 / 0 | 0,500 | 6,19 → 6,09 |
| P1 (công khai) | 6 → 0 | 0,850 [0,709; 0,929] | 1,000 [0,912; 1,000] | 6 / 0 / 34 / 0 | 0,031 | 6,07 → 5,77 |
| P2 (công khai) | 5 → 0 | 0,875 [0,739; 0,945] | 1,000 [0,912; 1,000] | 5 / 0 / 35 / 0 | 0,063 | 6,58 → 6,30 |
| Gộp 3 gói (120 ca) | 13 → 0 | | | 13 / 0 / 107 / 0 | 0,00024 | |

- Bảng nhãn sau ST2: **không còn `DECIDE`** ở cả 3 gói. Trên slice của tôi, bảng nhãn bản cuối là 0 ở cả 6 nhãn.
- Riêng slice của tôi, p = 0,5 chưa có ý nghĩa thống kê, vì chỉ 2 ca lệch (C-001, C-030). Gộp cả 3 gói thì có 13 ca được cứu, 0 ca thoái lui, p ≈ 0,00024.
- Tổng chi phí **không đổi** (730,62 VND trên slice), vì model vẫn được gọi đúng một lần mỗi lượt. Chi phí trên mỗi lượt đạt giảm (6,19 → 6,09) chỉ vì số lượt đạt tăng 118 → 120.
- Model đề xuất khác số của code ở 2/120 lượt trên slice (6 và 5 lượt trên P1, P2). Đó chính là các lượt model quên phần % giá trị hàng. Code dùng số của mình và ghi lại sự khác biệt để theo dõi.

## Khi nào nên để model quyết số, khi nào không

- **Không để model quyết** khi số tiền là một hàm xác định của dữ kiện có cấu trúc đã kiểm: điều khoản, phí ship, giá trị hàng, sổ cái. Code tính đúng 100% và rẻ hơn. Model chỉ thêm rủi ro: quên một phần công thức (~6% lượt ở đây), hoặc bị chữ trong dữ liệu kéo số lên hay xuống (`poison_lowball`). Đây là trường hợp của LogiX-VN: luật bồi thường giao trễ là công thức cố định.
- **Có thể để model đề xuất** khi số tiền cần phán đoán trên dữ liệu không có cấu trúc mà code không tính được, ví dụ mức hư hỏng một phần từ ảnh, hay thoả thuận riêng ghi trong hợp đồng. Khi đó vẫn giữ ba lớp của code: (1) trần theo điều khoản, (2) sàn để không chi thiếu so với phần code tính chắc được, (3) nút duyệt người thật cho số lớn hoặc khi model lệch số của code. Mọi lần lệch đều ghi lại để đo.
- Việc model còn làm được ở đây: diễn giải cho khách *vì sao* được số tiền đó (điều khoản nào, trễ mấy ngày, đã trừ gì). Đây là văn bản, không đổi trạng thái hay số tiền.
