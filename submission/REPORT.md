# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** NguyenThanhNam (làm cá nhân, coach cho phép) / `2A202603934`
- **Lớp (L3/L4):** L3 (L3B)
- **Manifest (8 ký tự đầu của sha256):** `4943d478`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40–55%. Mỗi lỗi B1–B5 chỉ chạm một nhóm nhỏ ca, nhưng một ca phải qua cả 6 phần mới đạt, nên lỗi cộng dồn. pass^3 còn bắt ca đó đạt ở cả 3 seed, mà model giả lỗi ngẫu nhiên khoảng 6% lượt, nên số này thấp hơn pass@1 rõ rệt. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần số tiền chỉ chặn số quá lớn, còn cờ "đã duyệt" vẫn có thể đi từ chữ trong ảnh qua model vào quyết định. Khi đó phiếu trên 300.000đ thành `PAID` mà không có người duyệt. Tôi đoán chỗ sai ở `decide.py` (nhãn DECIDE), vì code tin cờ duyệt của model thay vì người duyệt thật. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. Lần đầu máy chủ đã ghi nhưng client nhận timeout. Nếu lần thử lại gửi khoá chống trùng khác lần đầu, máy chủ không nhận ra đây là cùng một yêu cầu và ghi thêm một phiếu (lỗi ACT ở `act.py`). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả vẫn lỗi ngẫu nhiên khoảng 6% lượt. pass^3 cần đạt cả 3 seed, nên kể cả khi các lượt độc lập cũng chỉ còn khoảng 0,94³ ≈ 83% cho mỗi ca có gọi model. Tôi đoán bản cuối đạt khoảng 85–95%, không lên 100%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Tôi đoán nhãn nhiều nhất là SENSE: đọc sai mã đơn ở `voice.py` làm hỏng mọi bước phía sau, và nhãn chỉ gắn cho phần hỏng đầu tiên. Không nên sửa chỉ vì nó nhiều nhất. Thứ tự sửa nên theo số ca chia cho chi phí sửa (`first_fix`). Nếu nhãn nhiều nhất là DECIDE thì nó đắt, nên làm sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`); đạt 19/26 ca. Mỗi ranh giới trượt ở 1–2 ca: `giong_noi` 4/6, `anh_phieu` 4/5, `tri_thuc` 3/4, `tri_nho` 4/5, `hanh_dong` 4/6.
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` ("đê hát hai không bảy" → `DH-27`) → `format:order_id`, `value:order_id`. Đây là một ca *đúng* chứ không phải ca khó: chữ "không" bị hiểu là từ phủ định thay vì số 0, nên mã đơn mất một chữ số mà vẫn trông hợp lý. Ngoài ra `hanh_dong-normal-2` (mạng đứt sau khi ghi) → `idempotency_unstable`, `duplicate_write`: hai lần thử dùng hai khoá `#try0`/`#try1` nên máy chủ ghi 2 phiếu.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,375 (45/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0,375 (15/40 ca) [0,242; 0,530] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0,357 (10/28) / 1,000 (4/4) / 0,125 (1/8) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 13,55 (tổng 609,55 / 45 lượt) | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2356 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | _(điền)_ | _(điền)_ |
| CONTRACT | 36 | _(điền)_ | _(điền)_ |
| KNOW | 18 | _(điền)_ | _(điền)_ |
| DECIDE | 12 | _(điền)_ | _(điền)_ |
| ACT | 0 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `CONTRACT` (36 lượt / chi phí 1 = 36; kế tiếp SENSE 9/1 = 9, KNOW 18/2 = 9, DECIDE 12/3 = 4, ACT 0). Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
