# Mẫu kiểm tra D22: kết quả đã duyệt (D82)

Sinh bằng `python scripts/finreflectkg_audit_d22.py score` (commit `e22cec1`; bootstrap trong tầng B = 10.000, seed 20261108; trọng số tầng công ty–công ty 0,210, còn lại 0,790). Hướng dẫn chấm v2 tại `c6ec90d`. Nhãn cuối: người dùng thực hiện, có sự hỗ trợ của Claude (nhãn nháp v2 để đối chiếu ở vòng 2) và của một công cụ AI khác (đề xuất nhãn vòng 1); 23 dòng vòng 2 do người dùng tự quyết (`docs/decisions.md` D82 và ghi chú (1)–(9)).

## 1. Ước lượng chính (nhãn cuối, hướng dẫn v2)

| tầng | n | đúng / một phần / sai | nghiêm [Wilson 95%] | nới [Wilson 95%] |
|---|---|---|---|---|
| công ty–công ty | 50 | 17 / 31 / 2 | 0,34 [0,22; 0,48] | 0,96 [0,87; 0,99] |
| còn lại | 50 | 37 / 8 / 5 | 0,74 [0,60; 0,84] | 0,90 [0,79; 0,96] |
| **tổng có trọng số** | 100 | | **0,66** [0,55; 0,75] (Wald [0,56; 0,76]) | **0,91** [0,84; 0,97] (Wald [0,85; 0,98]) |

`unclear`: 0 dòng (độ nhạy bỏ chúng trùng số chính).

## 2. So với nháp và theo cách chấm trước D30

Cùng 100 cạnh, cùng trọng số. Nghiêm và nới là tổng có trọng số [bootstrap 95%].

| nhãn | hướng dẫn | công ty–công ty (đ/mp/s) | còn lại (đ/mp/s) | nghiêm công ty–công ty | nghiêm | nới |
|---|---|---|---|---|---|---|
| **cuối (đã duyệt)** | v2 | 17/31/2 | 37/8/5 | 0,34 | 0,66 [0,55; 0,75] | 0,91 [0,84; 0,97] |
| cuối (đã duyệt) | trước D30 | 17/31/2 | 29/16/5 | 0,34 | 0,53 [0,42; 0,64] | 0,91 [0,84; 0,97] |
| vòng 1 (trước đối chiếu) | v2 | 28/20/2 | 39/10/1 | 0,56 | 0,73 [0,64; 0,82] | 0,98 [0,94; 1,00] |
| vòng 1 (trước đối chiếu) | trước D30 | 28/20/2 | 30/19/1 | 0,56 | 0,59 [0,48; 0,70] | 0,98 [0,94; 1,00] |
| nháp v2 (Claude) | v2 | 16/32/2 | 37/8/5 | 0,32 | 0,65 [0,55; 0,75] | 0,91 [0,84; 0,97] |
| nháp v2 (Claude) | trước D30 | 16/32/2 | 29/16/5 | 0,32 | 0,53 [0,41; 0,64] | 0,91 [0,84; 0,97] |

Cách chấm trước D30 (`--pre-d30`): dòng `correct` có `hypothetical = yes` hoặc `supplies_tail_product = yes` tính là `partial` (8 dòng ở nhãn cuối).

## 3. Đồng thuận với nháp v2

Không trọng số, 100 dòng, KTC bootstrap theo dòng 95%. `unclear` tính là `incorrect`. **Lưu ý (ghi chú D82 (1)):** nhãn vòng 1 do một công cụ AI khác đề xuất và người dùng duyệt, nên đây là đồng thuận giữa (công cụ đó + người duyệt) và nháp của Claude subagent, không phải giữa một người chấm độc lập và LLM.

| so sánh | dạng nhãn | tỉ lệ trùng | kappa Cohen |
|---|---|---|---|
| vòng 1 – nháp v2 | verdict 3 mức | 0,82 [0,74; 0,89] | 0,66 [0,52; 0,79] |
| vòng 1 – nháp v2 | nhị phân nghiêm | 0,86 [0,79; 0,92] | 0,71 [0,58; 0,84] |
| vòng 1 – nháp v2 | nhị phân nới | 0,96 [0,92; 0,99] | 0,58 [0,00; 0,90] |
| cuối – nháp v2 (mô tả) | verdict 3 mức | 0,99 [0,97; 1,00] | 0,98 [0,94; 1,00] |
| cuối – nháp v2 (mô tả) | nhị phân nghiêm | 0,99 [0,97; 1,00] | 0,98 [0,94; 1,00] |
| cuối – nháp v2 (mô tả) | nhị phân nới | 1,00 [1,00; 1,00] | 1,00 [1,00; 1,00] |

Bảng chéo verdict vòng 1 (dòng) × nháp v2 (cột):

| | correct | partial | incorrect |
|---|---|---|---|
| correct | 53 | 14 | 0 |
| partial | 0 | 26 | 4 |
| incorrect | 0 | 0 | 3 |

Vòng 2: 23 dòng, đổi 19 (verdict đổi 17); trong 18 dòng verdict vòng 1 lệch nháp, 17 dòng đổi theo nháp (còn lệch: 13); 2/2 dòng cờ D30 lệch đổi theo nháp. Không tách được "nháp đúng, vòng 1 quá nới" với "neo theo nháp ở vòng 2".
Ghi chú `HD:` (hướng dẫn không nói rõ) ở 19 dòng: 1, 2, 3, 5, 6, 7, 14, 15, 17, 18, 23, 34, 37, 40, 58, 74, 77, 87, 92.

## 4. Theo quan hệ (nhãn cuối, v2)

n nhỏ, chỉ xem xu hướng. Có trọng số khi mẫu có cạnh ở mọi tầng mà quan hệ có cạnh.

| quan hệ | cạnh (cc / còn lại) | mẫu cc: đ/mp/s | mẫu còn lại: đ/mp/s | nghiêm có trọng số | nới có trọng số |
|---|---|---|---|---|---|
| `depends_on` | 3918 / 13080 | 4/10/0 | 1/5/4 | 0,14 | 0,69 |
| `partners_with` | 4609 / 639 | 3/14/0 | – | – | – |
| `operates_in` | 190 / 22407 | – | 16/0/0 | – | – |
| `impacted_by` | 155 / 8369 | – | 9/0/0 | – | – |
| `has_stake_in` | 2764 / 1236 | 5/2/0 | – | – | – |
| `produces` | 131 / 7499 | – | 7/0/0 | – | – |
| `subject_to` | 398 / 4327 | 0/1/1 | 2/1/1 | 0,46 | 0,73 |
| `competes_with` | 2359 / 253 | 3/2/0 | – | – | – |
| `supplies` | 1319 / 2447 | 1/0/0 | 2/2/0 | 0,68 | 1,00 |
| `invests_in` | 790 / 1575 | 1/1/0 | – | – | – |
| `announces` | 97 / 1197 | 0/0/1 | – | – | – |
| `involved_in` | 535 / 486 | 0/1/0 | – | – | – |

## 5. Giới hạn (D82 (f) và ghi chú)

- D30 sửa hướng dẫn sau khi đã thấy nháp v1 của chính mẫu này; vì vậy báo kèm số theo cách chấm trước D30.
- Ước lượng theo quan hệ có n nhỏ.
- Mỗi cạnh chỉ chấm một dòng nguồn đại diện (35/100 cạnh có hơn một dòng gốc).
- Một người duyệt; nhãn vòng 1 do một công cụ AI khác đề xuất; ở vòng 2, 17/18 dòng lệch được đổi theo nháp.
- Hướng dẫn không định nghĩa "quá mơ hồ"; cách đọc của người dùng ghi ở ghi chú D82 (7).
- Khung mẫu loại 175 cạnh của hai mẫu cũ (0,2%). Giới hạn "D17–D18 chọn nhờ mẫu" thuộc mẫu cũ seed 20261104, không áp cho mẫu này.
