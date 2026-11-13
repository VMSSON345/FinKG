# Hệ thống đầu-cuối FinHRM-KG (D58)

Tài liệu thiết kế và tiến độ của hệ thống chạy được: câu hỏi → DSL → thực thi trên KG tài chính → đáp án hai tầng kèm vết suy luận. Quyết định gốc: `docs/decisions.md` D58 (2026-11-05). Người dùng duyệt toàn bộ tệp ngày 2026-11-07 (phiên 19); sau đó Claude chỉ cập nhật các dòng trạng thái đã lỗi thời và ghi một nhận định ở 17.7 là giả thuyết (không đổi số; DIARY phiên 19); người dùng duyệt cả các sửa này. KG đầu tiên: FinReflectKG-sub v1 (`docs/finreflectkg_sub.md`; chưa đóng băng, chờ D28, nên dữ liệu tách khỏi mã).

## 1. Kiến trúc

```
câu hỏi (EN hoặc VI)
   │  bộ phân tích: Qwen3-8B Q4 + GBNF (docs/dsl.md) + vòng kiểm tra D67 + suy nghĩ D71   (bước 3)
   ▼
DSL  ──►  cấu trúc truy vấn BetaE (tuple id)  ──►  hai bộ thực thi song song
                                                     │
          ┌──────────────────────────────────────────┴───────────────────────────────┐
          │ Tầng 1 "khớp trên KG hiện có"            │ Tầng 2 "dự đoán"               │
          │ finhrm.kg.symbolic.SymbolicExecutor      │ QueryExecutor (UltraQuery)      │
          │ trên đồ thị + closure(luật tay)          │ B2, đường luật tắt (D61)        │
          │ tập chính xác, vết theo nút, nguồn 10-K  │ xếp hạng, loại đáp án tầng 1    │
          └──────────────────────────────────────────┴───────────────────────────────┘
                                                     ▼
                        demo web HTML/JS (D63): DSL, đồ thị truy vấn, top-k mỗi nút, hai tầng đáp án   (bước 4)
```

- **Tầng 1** không có tham số học. Đáp án là "có trong KG (có thể qua luật)", không phải "đúng": KG do LLM trích từ 10-K (độ chính xác cạnh nghiêm 0,66, nới 0,91 theo mẫu D22 đã duyệt, D82). Mỗi cạnh có nguồn (`build/edges.tsv`: `triplet_id`, `source_file`, `page_id`, `chunk_id`; `chunk_text` nối từ parquet gốc), cạnh suy ra có luật và cạnh thân.
- **Tầng 2** dùng bộ suy luận tốt nhất trên valid. FinHRM là bộ suy luận cắm vào được cùng giao diện, chỉ xuất hiện trong bảng RQ4.
- Cùng một cấu trúc truy vấn BetaE cho cả hai tầng và cho bộ sinh truy vấn, nên FinLogicQA chấm được bằng cùng mã.

## 2. Các bước (D58) và trạng thái

| Bước | Nội dung | Trạng thái |
|---|---|---|
| 1 | Tầng ký hiệu: thực thi chính xác, luật tay, suy diễn tiến; đồng thời là phép đo RQ2 | **Phần A (train) xong 2026-11-05**; phần B xong: D59/D60, (i)–(ii) mục 3.4, kiểm thủ công 3.5 (đã duyệt), (iii)–(iv) mục 3.6 |
| 2 | Vết suy luận từ `QueryExecutor` (DAG, top-k mỗi nút), độ trung thực vết | **Xong 2026-11-05** (mục 5): hai tầng cùng một đồ thị nút; đo theo D62 trên toàn bộ valid (5.4); kiểm thủ công 50 vết, người dùng đã duyệt (5.5) |
| 3 | DSL, bộ phân tích Qwen3-8B + GBNF, FinLogicQA tiếng Anh nhỏ, hai chế độ (DSL chuẩn / DSL do LLM sinh) | phần (a) xong (mục 6, D63); vòng kiểm tra DSL (mục 6.3, D67); phủ định (mục 9, D68); phần (c) câu người viết (mục 10, D65); tiếng Việt (mục 13, D75); chọn ví dụ theo câu hỏi (mục 11, D70, không nhận); suy nghĩ vào our method (mục 15, D71); phản hồi thực thi (mục 16, D77, không nhận); **tập test cuối EN + VI (mục 17, D78)** |
| 4 | Demo web HTML/JS (không Streamlit, D63 (6), D64) | xong (mục 7, `docs/demo.md`) |
| — | Mốc LLM: Qwen đóng sách, Qwen Think-on-Graph, so với hệ thống (D66) | xong trên 270 câu (a) (mục 8), 120 câu phủ định (mục 9, D68), 54 câu người viết (mục 10); trên tập test cuối thêm KB-BINDER(6)-R (mục 17, D78/D79) |

## 3. Bước 1: tầng ký hiệu và luật tài chính

Mã: `src/finhrm/kg/rules.py` (luật, thống kê AMIE, `closure`, `relation_ranges`), `src/finhrm/kg/symbolic.py` (`SymbolicExecutor`, trùng `sampler.execute`, có vết theo nút), `scripts/rq2_rule_stats.py`; test `tests/test_rules.py` (11, so với tính tay và với `sampler.execute` trên đồ thị ngẫu nhiên).

### 3.1. Luật ứng viên

15 luật Horn viết tay trên 17 quan hệ của FinReflectKG-sub, thân dài 1–2, có ràng buộc họ nút; mỗi luật kèm lý do tài chính (`rules.CANDIDATES`). Ba nhóm theo bản chất:
- **định nghĩa** (đúng theo nghĩa quan hệ): `partners_with`, `competes_with` đối xứng; `regulates(x, c) ↔ subject_to(c, x)`; `acquires → has_stake_in`; `invests_in → has_stake_in`;
- **miền tài chính, không chắc chắn**: `has_stake_in` bắc cầu (tồn tại cổ phần gián tiếp); công ty mua lại kế thừa sản phẩm và địa bàn; rủi ro nguồn cung `depends_on(c, m) ∧ causes_shortage_of(e, m) → impacted_by(c, e)`;
- **thống kê, dự kiến yếu**: cùng sản phẩm với đối thủ, cùng địa bàn với đối tác, phụ thuộc nhà cung cấp của đầu vào, `impacts` là nghịch đảo của `impacted_by`.

### 3.2. Phần A: thống kê trên train (chỉ train; `results/rq2/rule_stats_train.{json,md}`)

Độ tin cậy chuẩn (std), PCA (AMIE), độ phủ đầu; cột cuối là std trên cặp **cả hai là công ty nộp** (556 nút), vì 93–98% cạnh có đầu là công ty nộp nên cạnh ngược chỉ có thể được trích khi bên kia cũng nộp 10-K.

| Luật | std | PCA | support | cặp mới | std (nộp–nộp) |
|---|---|---|---|---|---|
| `regulated_subject` | 0,50 | **0,66** | 584 | 574 | – |
| `acquire_stake` | 0,60 | **0,64** | 225 | 153 | 0,72 (n = 18) |
| `invest_stake` | 0,60 | **0,61** | 427 | 291 | 0,46 (n = 56) |
| `acquire_region` | 0,31 | 0,41 | 140 | 313 | – |
| `acquire_product` | 0,23 | 0,31 | 53 | 175 | – |
| `competes_sym` | 0,05 | 0,27 | 104 | 2.016 | 0,20 (n = 493) |
| `stake_region` | 0,21 | 0,23 | 1.198 | 4.556 | – |
| `subject_regulates` | 0,20 | 0,23 | 584 | 2.391 | – |
| `partner_region` | 0,18 | 0,19 | 2.761 | 12.884 | – |
| `partners_sym` | 0,02 | 0,13 | 98 | 4.070 | 0,10 (n = 590) |
| `shortage_impact` | 0,11 | 0,11 | 200 | 1.617 | – |
| `competitor_product` | 0,07 | 0,07 | 371 | 5.284 | – |
| `stake_transitive` | 0,06 | 0,06 | 86 | 1.457 | 0,05 (n = 83) |
| `supplier_dependence` | 0,006 | 0,006 | 85 | 13.326 | 0,003 |
| `impacted_impacts` | 0,001 | 0,003 | 5 | 6.555 | – |

Đọc (trên train, trước khi chạm valid):
- Chỉ ba luật đạt PCA ≥ 0,5: hai luật "mua lại / đầu tư → có cổ phần" và "bị điều tiết → chịu sự quản lý". Closure của ba luật này trên train: **1.003 cạnh** (1,3% train), dừng sau một vòng.
- Hai luật đối xứng đúng về nghĩa nhưng KG chỉ ghi chiều ngược ở 2–5% cặp, và **kể cả giữa hai công ty nộp cũng chỉ 10–20%**. Đây là độ không đầy đủ của trích xuất, không phải luật sai: mỗi bên chỉ kể quan hệ quan trọng với mình. Hệ quả cho RQ2: độ tin cậy đo trên KG là cận dưới rất lỏng cho luật đúng; luật miền và luật đào tự động phải được đánh giá khác nhau.
- Luật rủi ro nguồn cung, luật trọng tâm của đề cương, chỉ 0,11: `impacted_by` trong KG chủ yếu là sự kiện vĩ mô (covid-19, lạm phát, thiên tai) chứ không phải sự kiện gây thiếu hụt một đầu vào cụ thể.
- `impacts` không phải nghịch đảo của `impacted_by` (0,001): đầu của `impacts` phần lớn là công ty. Loại.
- Closure của cả 15 luật là 5 triệu cạnh (các luật yếu nhân lên qua vòng), xác nhận rằng không thể dùng luật thống kê trong suy diễn tiến đến bão hòa.

Phạm vi đuôi theo quan hệ (`results/rq2/relation_ranges_train.json`, họ ≥ 1% và ≥ 20 cạnh): chặt với `operates_in` (địa lý, ngành, hàng hóa), `produces`, `causes_shortage_of`, `competes_with`, `acquires`; gần như không ràng buộc với `depends_on`, `impacted_by`, `regulates`, `subject_to` (7 họ) vì gán loại nhiễu. Độ đo vi phạm sẽ báo theo quan hệ.

### 3.3. Phần B: đo trên valid (tiêu chí chốt ở D59, 2026-11-05, trước khi đọc valid)

Trên 16 loại truy vấn valid của v1 (5.000/loại; `1p` 5.476), với đồ thị **train** và closure của tập luật được nhận:
1. **Mức cạnh**: trong các cạnh suy ra trên train, tỉ lệ có trong cạnh valid (được xác nhận), tỉ lệ không có (chưa biết, thế giới mở). Không chạm test.
2. **Mức truy vấn, tầng 1**: thực thi chính xác trên train (= đáp án dễ) và trên train + closure. Báo: số đáp án khó được tầng 1 tìm lại (recall khó), và số đáp án tầng 1 **không** nằm trong tập đáp án đầy đủ của valid (sai so với đồ thị valid). Theo loại truy vấn và tổng.
3. **Nhất quán**: tỉ lệ đáp án ở top-10 của tầng 2 có họ nằm ngoài phạm vi đuôi của quan hệ cuối (giao: giao các phạm vi; phủ định: lấy nhánh dương); có và không có đường luật. Cần GPU và bộ suy luận trên FinReflectKG-sub (B2 nếu còn checkpoint, hoặc `ultraquery.pth` zero-shot).
4. **Tầng 2 có/không đường luật**: MRR trên đáp án khó (máy M0c, luật tay thay luật đào, cùng cấu hình cố định).

Không có cổng đạt/trượt cho phần B; đây là bảng RQ2. Ngưỡng chốt ở D59: tập luật (a) 3 luật PCA ≥ 0,5 và support ≥ 50 (dùng cho tầng 1 và demo) và (b) 6 luật định nghĩa (chỉ để báo; chênh (b) − (a) là cận dưới độ chính xác luật đối xứng); phạm vi đuôi ≥ 1% và ≥ 20 cạnh trên train, báo theo quan hệ; bộ suy luận tầng 2 = B2 nếu `best.pt` nạp được, dự phòng `ultraquery.pth` zero-shot, `ultra_50g` bị loại; đường luật tay với cấu hình cố định ký hiệu K = 3, β = 1; toàn bộ valid, không chấm test.

### 3.4. Kết quả phần B, phần CPU (2026-11-05; `scripts/rq2_valid_eval.py`, `results/rq2/valid_phaseB.{json,md}`, closure `valid_phaseB_closure_{a,b}.tsv.gz`)

Toàn bộ valid (80.476 truy vấn, 16 loại); thực thi chính xác bằng `sampler.execute` (trùng `SymbolicExecutor`); đáp án trên train trùng tập dễ ở mọi truy vấn (0 lệch). Closure trên train: (a) 1.003 cạnh (một vòng), (b) 9.480 cạnh.

**Phát hiện cấu trúc (không lường trước khi ghi D59):** v1 chia 90/5/5 **theo cặp nút không thứ tự** (D15), nên không cạnh valid nào chung cặp (h, t) với một cạnh train. Mọi luật được nhận ở D59 có thân dài 1, cạnh suy ra chung cặp với cạnh thân (nằm trong train) → **không cạnh suy ra nào có thể nằm trong valid, theo cấu trúc**. Hệ quả:
- (i) mức cạnh: 0 / 1.003 (a) và 0 / 9.480 (b) được xác nhận, bằng 0 theo cách chia, không phải do luật. Với cách chia này, "cạnh suy ra có trong KG" chỉ đo được trên chính train, tức là std/PCA của phần A.
- (ii) mức truy vấn: với `1p`, `2i`, `3i`, `4i` và nhánh phủ định, đáp án khó đòi hỏi một cạnh valid ngay trước đích nên recall bằng 0 theo cấu trúc; chỉ chuỗi và các loại có phép chiếu sau giao/hợp mới có thể gặp đáp án khó qua đường khác.

| | (a) 3 luật | (b) 6 luật |
|---|---|---|
| recall đáp án khó, micro / macro, 16 loại | 0,003 / 0,001 | 0,014 / 0,007 |
| `3p` / `4p` recall micro | 0,008 / 0,008 | 0,030 / 0,048 |
| đáp án mới so với train | 40.122 | 291.463 |
| phần đáp án mới là đáp án khó ("new prec.") | 0,019 | 0,013 |
| đáp án mới ngoài tập đáp án đầy đủ valid ("extra") | 39.377 | 287.615 |
| đáp án train bị mất do nhánh phủ định nở ra ("lost") | 663 | 2.109 |
| tỉ lệ truy vấn đổi tập đáp án | 0,071 | 0,152 |

Đọc: "extra" **không** đồng nghĩa với sai; với cách chia theo cặp, đáp án do luật thân dài 1 sinh ra **không thể** được KG valid xác nhận ở một bước, nên bảng này là cận dưới rất lỏng (gần 0) cho độ chính xác của tầng 1 có luật. Chênh (b) − (a) (+0,011 micro) cũng chỉ là cận dưới (D59 (1)). Kết luận tạm: trên FinReflectKG-sub v1, đóng góp của luật tay vào độ chính xác **không đo được bằng KG** ở mức có ý nghĩa; cần nguồn xác nhận khác (nhãn tay trên mẫu cạnh suy ra kèm đoạn 10-K của cạnh thân) hoặc cách chia khác. Người dùng quyết (D60): giữ bảng kèm chú thích cấu trúc; đo độ chính xác luật bằng nhãn tay trên mẫu 60 cạnh suy ra (3.5); D59 và D15 giữ nguyên.

### 3.5. Kiểm thủ công 60 cạnh suy ra của tập (a) (D60 (c); `scripts/rq2_rule_sample.py`, `scripts/rq2_rule_audit_report.py`, `results/rq2/rule_audit/`)

Vì (i) bằng 0 theo cấu trúc (3.4), độ chính xác của luật (a) đo bằng nhãn trên mẫu 20 cạnh/luật rút từ closure(a) trên train (seed 20261105), mỗi cạnh kèm cạnh thân, `rows`, `triplet_id` đầu tiên và `chunk_text` 10-K nối bằng DuckDB (60/60 có đoạn, độ dài trung vị 4.091 ký tự). Thang nhãn, định nghĩa "đúng" theo cách đọc của luật, cờ `body_wrong`, hai độ đo: xem D60 (c).

**Kết quả sau duyệt (2026-11-05; người dùng duyệt 60/60, ghi chú ở `review_notes_2026-11-05.tsv`; `summary.md`, Wilson 95%).** So với nhãn nháp của Claude: đổi 1 nhãn (id 58: `khong_du_thong_tin` → `dung`, câu "a 25% ownership stake in an unconsolidated joint venture" nằm cuối đoạn, nháp đã cắt đoạn ở 3.500 ký tự) và 2 cờ thân (id 3 bảng từ viết tắt, id 4 "information sharing programs ... with the U.S. government": thân không được ủng hộ → `body_wrong` 1); id 27, 52 giữ `dung` kèm ghi chú "cổ phần lịch sử, đã bán trước cuối kỳ".

| luật | thân sai / 20 | thân đúng | đúng / sai / ? | nghiêm | nới |
|---|---|---|---|---|---|
| `regulated_subject` | 9 (0,45 [0,26; 0,66]) | 11 | 11 / 0 / 0 | 1,00 [0,74; 1,00] | 1,00 |
| `acquire_stake` | 4 (0,20 [0,08; 0,42]) | 16 | 14 / 2 / 0 | 0,88 [0,64; 0,97] | 0,88 |
| `invest_stake` | 10 (0,50 [0,30; 0,70]) | 10 | 4 / 6 / 0 | 0,40 [0,17; 0,69] | 0,40 |
| tổng | 23 (0,38 [0,27; 0,51]) | 37 | 29 / 8 / 0 | 0,78 [0,63; 0,89] | 0,78 |

Đọc (khớp kỳ vọng ghi trước ở D60 (d)): luật `regulated_subject` gần như không sai khi cạnh thân đúng; lỗi ở luật này là lỗi trích xuất (tòa án, công tố, hãng xếp hạng, Bộ Quốc phòng được gán `regulates`; thực thể chung "investment firm", "life science industry tenant"; gộp "fannie mae" vào `co:acgl`). `acquire_stake` sai ở hai kiểu đúng như dự đoán: thương vụ chưa hoàn tất (`NXPI`–TTTech Auto) và mua tài sản (`WAB`–American Standard). `invest_stake` yếu: "invests in" trong 10-K phần lớn là trái phiếu (`AFL`–JPM), phí cấp phép (`BMY`–Evotec), hợp tác R&D, đầu tư bất động sản, quỹ hưu; chỉ 4/10 là vốn cổ phần. Tỉ lệ thân sai 0,38 trên 60 cạnh (một ước lượng độ chính xác KG, cùng cỡ với D22 nghiêm 0,65). Hệ quả: tầng 1 báo riêng từng luật; `invest_stake` không gọi là "định nghĩa" trong khóa luận.

### 3.6. Phần B, phần GPU: tầng 2 (B2) có/không đường luật tay (D59 (4) (iii)–(iv); `scripts/rq2_tier2_eval.py`, `scripts/rq2_tier2_report.py`, `results/rq2/tier2_B2.{json,md}`, lượt `outputs/rq2_tier2/B2/`)

Toàn bộ valid 16 loại (80.476 truy vấn), B2 (`best.pt` Kaggle, bước 36.000) qua `QueryExecutor`; lượt một **trùng `evaluate()` từng truy vấn** (chênh RR tối đa 0 ở cả 16 loại, batch 16). Đường luật: luật (a) dưới dạng thân dài 1 ở mọi nút chiếu (`rule_path`, nhánh ký hiệu, K = 3, β = 1, trọng số = std trên train: 0,50 / 0,60 / 0,60), cả quan hệ đầu và nghịch đảo. Top-10 lấy sau khi che đáp án dễ (train). Laptop RTX 4060, 55 phút, đỉnh 0,3 GiB.

| | một lượt | có luật |
|---|---|---|
| MRR macro 16 loại | 0,1586 | 0,1571 (**−0,15 điểm**, KTC 95% ghép đôi [−0,18; −0,13]) |
| vi phạm phạm vi đuôi / top-10 (toàn bộ truy vấn có ràng buộc) | 0,039 | 0,040 |

- **(iv)** Luật làm **giảm** MRR ở cả 16 loại (0 loại tăng); giảm nhiều nhất ở chuỗi, hợp, phủ định (`pni` −0,27, `3p` −0,25, `2u` −0,24, `inp` −0,22), gần 0 ở giao (`3i` −0,02). Theo quan hệ cuối: `+has_stake_in` 0,040 → 0,016 (n = 2.346) và `-has_stake_in` 0,078 → 0,067 kéo toàn bộ; `+subject_to` 0,070 → 0,075 là quan hệ duy nhất tăng rõ. Cơ chế (cùng nguồn với 3.4): trên cách chia theo cặp, đáp án do luật thân dài 1 đưa vào ở bước cuối (đích của `acquires`/`invests_in` từ cùng điểm neo) **không bao giờ** là đáp án khó, nhưng được cộng vào với trọng số 0,6 nên đẩy đáp án khó xuống. Phần "luật giúp phép giao" quan sát trên +H (D56) không tái hiện ở đây (`2i` −0,05, `4i` −0,10).
- **(iii)** Tỉ lệ vi phạm gần như không đổi (0,039 → 0,040); theo loại: cao nhất ở phủ định (`2in` 0,118, `pni` 0,117; 32–34% truy vấn có ít nhất một vi phạm trong top-10), thấp ở chuỗi dài (`3p` 0,009). Theo quan hệ cuối: bằng 0 theo cấu trúc ở các quan hệ phạm vi lỏng (`+depends_on`, `+impacted_by`, `+regulates`: 7 họ); cao ở `-causes_shortage_of` 0,19, `-announces` 0,13, `-impacts` 0,10, `+operates_in` 0,065. Luật chỉ đổi rõ ở `-subject_to` 0,031 → 0,068 (thân `+regulates` có đích ngoài họ company).
- Kết luận cho RQ2 trên tầng 2: với bộ suy luận ở ngang sàn (D23 trượt) và cách chia D15, đường luật tay **không** cải thiện xếp hạng và không giảm vi phạm; số dương duy nhất là `+subject_to`. Không có cổng; không chọn lại cấu hình trên valid. Giá trị còn lại của luật trong hệ thống nằm ở **tầng 1** (đáp án có vết + đoạn 10-K) và ở bảng kiểm thủ công 3.5.

## 4. Giới hạn đã biết

- KG do LLM trích, thiên về công ty nộp; luật đúng về nghĩa vẫn có độ tin cậy đo được thấp (3.2). Tầng 1 vì vậy gọi là "khớp trên KG hiện có".
- Bộ suy luận mạng trên FinReflectKG-sub ở ngang sàn tra cứu (cổng D23 trượt): tầng 2 chủ yếu là minh họa và nơi đo vi phạm, không phải nguồn đáp án đáng tin.
- Cách chia theo cặp nút (D15) làm mức cạnh và `1p`/giao của RQ2 bằng 0 theo cấu trúc với luật thân dài 1 (mục 3.4); độ chính xác luật trên KG chỉ đo được trên train (phần A).
- Thứ tự nút trong vết của hai tầng đã khớp từng nút (mục 5.1): `SymbolicExecutor` chạy trên chính chương trình hậu tố nhị phân của ULTRA. Hệ quả: vết tầng 1 của `3i`/`4i`/`3in` là giao lồng nhau gập trái, không phải giao n ngôi.
- KG là ảnh chụp tĩnh (D69): thêm báo cáo mới cần trích xuất lại bộ ba và gộp thực thể, ngoài phạm vi; repo không có bộ trích xuất. Tầng 1 dùng ngay cạnh mới; tầng 2 (B2, không có bảng nhúng thực thể) về thiết kế không cần huấn luyện lại khi thêm nút và cạnh cùng 17 quan hệ, nhưng chưa kiểm chứng, và cách chia D15 không cho bằng chứng theo thời gian.
- KG lưu cặp quan hệ nghịch đảo (`impacts`/`impacted_by`, `regulates`/`subject_to`) thành hai tập cạnh riêng và các quan hệ đối xứng (`competes_with`, `partners_with`) có chiều, vì mỗi cạnh được trích riêng từ một 10-K. DSL đúng nghĩa nhưng chọn quan hệ nghịch đảo cho tập đáp án khác: khoảng một nửa lỗi khớp DSL của our method trên tập test là loại này (mục 17.7, D80). Không sửa KG v1.

## 5. Bước 2: vết suy luận và độ trung thực vết (xong 2026-11-05; D62)

### 5.1. Một đồ thị nút cho hai tầng
- `finhrm.kg.symbolic.nested_to_postfix` lặp lại đúng đệ quy của `ultra.query_utils.Query.nested_to_postfix` (phép giao/hợp nhị phân, gập trái); `decode_ultra` đọc thẳng mã bit của một hàng `Query`. `SymbolicExecutor.run_postfix` tạo đúng một nút cho mỗi token, nên nút j của tầng 1 là nút j của `ExecState` (tầng 2) cho cùng truy vấn: `3i` = `and(and(b1, b2), b3)`, cha `[trái, phải]`. Tập đáp án không đổi (vẫn trùng `sampler.execute`). Kiểm: `tests/test_executor.py::test_symbolic_program_matches_executor_dag` (16 mẫu BetaE, trong Docker), `tests/test_faithfulness.py`, `tests/test_rules.py`.
- `finhrm.eval.faithfulness.Program` mô tả DAG chung (từ một hàng `ExecState` hoặc từ `Result` của tầng 1); `exact_node_sets` cho tập chính xác từng nút trên một đồ thị bất kỳ.

### 5.2. Nội dung vết tầng 2
- `ExecState.topk(k)`: top-k thực thể và độ thuộc của mọi nút (B, M, k). Nút NOT có độ thuộc ≈ 1 ở gần hết thực thể nên demo sẽ hiển thị "phần bù của nút cha", không top-k.
- `QueryExecutor.intervene(state, graph, idx, nodes, mode)`: giữ-chỉ (`keep`) hoặc bỏ (`drop`) các thực thể `idx` ở các nút `nodes`, tính lại mọi nút hậu duệ theo thứ tự tô-pô (nút được đánh dấu cũng tính lại trước nếu cha đã đổi). Dùng cho phép đo can thiệp.

### 5.3. Phép đo (chốt ở D62, 2026-11-05, ghi và commit trước khi chạy)
- **Nền tảng (grounding)** `ground(prog, G, a, allowed)`: đáp án `a` có một dẫn xuất trên đồ thị G (gán một thực thể cho mỗi nút trên đường từ điểm neo tới đích, mọi cạnh chiếu có trong G, nhánh phủ định kiểm trên tập chính xác của nhánh) sao cho mọi nút bị ràng buộc lấy thực thể trong top-k hiển thị của nó. Trả về một nhân chứng để demo tô đường đi.
- Nút bị ràng buộc: (β) chỉ biến tồn tại (nút đứng trước một phép chiếu khác; `Program.existential`) hoặc (α) mọi nút hiển thị không phải đích (`Program.displayed`).
- Sàn: top-k theo bậc trên train (`popularity_topk`) đặt ở mọi nút ràng buộc.
- Độ chính xác nút so với tầng 1: `node_precision` = |top-k ∩ tập chính xác trên train| / k tại nút chiếu không phải đích.
- Can thiệp: `keep`/`drop` top-k tại các nút ràng buộc; báo MRR, ΔMRR, tỉ lệ top-1 và đáp án khó tốt nhất không đổi.
- Mã chạy: `scripts/trace_dump.py` (GPU, Docker: một lượt B2, luật tắt theo D61, kiểm trùng `evaluate()` bằng `--check`, lưu DAG + top-K + can thiệp vào `outputs/trace/<tên>/<loại>.npz`) rồi `scripts/trace_faithfulness.py` (CPU, finkg: nền tảng trên train và train+valid cho hai đáp án, sàn, độ chính xác nút; `results/trace/<tên>/faithfulness.{json,md}`). Test khói trên dữ liệu tổng hợp: `tests/test_trace_scripts.py`.

### 5.4. Kết quả độ trung thực vết (D62 (1)–(6), (8); `scripts/trace_dump.py` 45 phút GPU laptop + `scripts/trace_faithfulness.py` 4 phút CPU; `outputs/trace/B2/`, `results/trace/B2/faithfulness.{json,md}`)

Thiết lập: B2 một lượt, luật tắt (D61), toàn bộ valid 16 loại (80.476 truy vấn); lượt một trùng `evaluate()` ở cả 16 loại (chênh 0) và MRR một lượt trùng bảng 3.6. Nút ràng buộc = biến tồn tại (β); 7 loại không có biến tồn tại (`1p 2i 3i 4i 2u 2in 3in`) chỉ có F3. Hai bảng "trên train" của báo cáo bằng 0 theo cấu trúc (đáp án khó không dẫn xuất được trên train; top-1 đã loại đáp án train) và chỉ là kiểm định nghĩa, không chép lại ở đây.

**F1. Vết có nền tảng, đáp án khó xếp hạng cao nhất, đồ thị train + valid** (cột "có dẫn xuất" = 1,000 ở mọi loại, đúng định nghĩa):

| loại | nút ràng buộc/truy vấn | grounded@1 | grounded@3 | grounded@10 | sàn phổ biến@10 |
|---|---|---|---|---|---|
| 2p | 1 | 0,492 | 0,728 | **0,836** | 0,019 |
| 3p | 2 | 0,101 | 0,256 | **0,454** | 0,001 |
| 4p | 3 | 0,041 | 0,137 | **0,287** | 0,000 |
| ip | 1 | 0,777 | 0,903 | **0,955** | 0,015 |
| pi | 1 | 0,374 | 0,576 | **0,714** | 0,058 |
| up | 1 | 0,355 | 0,616 | **0,782** | 0,026 |
| inp | 1 | 0,445 | 0,673 | **0,802** | 0,016 |
| pin | 1 | 0,407 | 0,685 | **0,820** | 0,021 |
| pni | 1 | 1,000 | 1,000 | 1,000 | 1,000 |

- Đọc: với `2p`, 84% đáp án khó tốt nhất có một dẫn xuất mà thực thể trung gian nằm trong top-10 hiển thị; sàn phổ biến chỉ 2%. Giảm theo độ sâu: `2p` > `3p` > `4p` (mỗi nút tồn tại thêm là một lần phải lọt top-10).
- **`pni` suy biến**: biến tồn tại duy nhất nằm trong nhánh bị phủ định, không bao giờ ở trên đường dẫn xuất (chỉ kiểm ràng buộc trên tập chính xác), nên grounded@k = có dẫn xuất = 1 với mọi k và cả sàn. Không đọc gì từ dòng này; D62 (3) đã nêu nút ràng buộc theo cấu trúc nhưng chưa lường trường hợp này, ghi là hạn chế của định nghĩa.
- **Top-1 dự đoán (đáp án demo)**: tỉ lệ có dẫn xuất trên train + valid rất thấp: `2p` 0,063, `3p` 0,074, `4p` 0,086, `ip` 0,092, `pi` 0,131, `up` 0,045, `inp` 0,057, `pin` 0,030 (và các loại không biến tồn tại: `2i` 0,246, `3i` 0,514, `4i` 0,703, `1p` 0,038, `2u` 0,025, `2in` 0,017, `3in` 0,129, `pni` 0,011); trong số đó grounded@10 chiếm phần lớn (`2p` 0,042/0,063, `ip` 0,084/0,092). Tức đáp án tầng 2 hiện trong demo **hầu hết không kiểm chứng được trên KG** (thế giới mở: không đồng nghĩa với sai), đúng với vai trò "dự đoán" và với việc B2 ở ngang sàn tra cứu (D23). Demo phải hiện rõ hai trạng thái "kiểm chứng được qua vết" / "không kiểm chứng được".

**F3. Độ chính xác nút so với tầng 1** (tập chính xác trên train, nút chiếu không phải đích; P@k bị chặn trên bởi min(1, |tập chính xác|/k) nên thấp ở nút cạnh điểm neo có tập nhỏ):

| loại | nút (khác rỗng) | rỗng | P@1 | P@3 | P@10 |
|---|---|---|---|---|---|
| 2p | 4.835 | 165 | 1,000 | 0,673 | 0,325 |
| 3p | 9.715 | 285 | 0,948 | 0,787 | 0,550 |
| 4p | 14.514 | 486 | 0,946 | 0,797 | 0,587 |
| 2i / 3i / 4i | 9.787 / 14.733 / 19.669 | 213 / 267 / 331 | 1,000 | 0,96 / 0,96 / 0,94 | 0,875 / 0,861 / 0,835 |
| ip | 9.843 | 157 | 1,000 | 0,787 | 0,516 |
| pi | 14.695 | 305 | 1,000 | 0,933 | 0,829 |
| 2u / up | 9.987 / 9.824 | 13 / 176 | 1,000 | 0,962 / 0,697 | 0,863 / 0,358 |
| 2in / 3in | 9.986 / 14.992 | 14 / 8 | 1,000 | 0,973 / 0,981 | 0,905 / 0,934 |
| inp / pin / pni | 9.946 / 14.843 / 14.874 | 54 / 157 / 126 | 1,000 / 1,000 / 0,999 | 0,840 / 0,898 / 0,921 | 0,512 / 0,725 / 0,803 |

- Đọc: thực thể đứng đầu mỗi nút trung gian gần như luôn thuộc tập chính xác (P@1 ≈ 1), tức B2 tái tạo đúng các cạnh train ở các nút trung gian; P@10 thấp ở `2p`/`up` vì tập chính xác của nút kề điểm neo nhỏ (trung bình 3,7 đáp án cho `1p`), không phải vì sai. Các nút có tập chính xác rỗng trên train (0,1–3%) là nút mà dẫn xuất chỉ tồn tại qua cạnh valid.

**F2. Can thiệp** (k = 10, chế độ β; `crisp` = cỡ tập rõ ≥ 0,5 trung bình của nút ràng buộc; "giữ" = tỉ lệ MRR còn lại sau giữ-chỉ-top-10):

| loại | crisp | MRR | giữ-chỉ: MRR (giữ) | xóa top-10: ΔMRR | xóa ngẫu nhiên 10: ΔMRR | top-1 không đổi (giữ / xóa / ngẫu nhiên) |
|---|---|---|---|---|---|---|
| 2p | 8,0 | 0,0501 | 0,0431 (86%) | −0,0001 | +0,0048 | 0,15 / 0,23 / 0,30 |
| 3p | 40,6 | 0,0487 | 0,0375 (77%) | −0,0085 | −0,0065 | 0,13 / 0,27 / 0,37 |
| 4p | 48,6 | 0,0456 | 0,0313 (69%) | −0,0076 | −0,0071 | 0,11 / 0,29 / 0,37 |
| ip | 2,0 | 0,0480 | 0,0769 (160%) | −0,0129 | −0,0040 | 0,17 / 0,52 / 0,60 |
| pi | 88,2 | 0,1470 | 0,1596 (109%) | +0,0159 | +0,0229 | 0,38 / 0,41 / 0,45 |
| up | 365,8 | 0,0420 | 0,0334 (80%) | +0,0022 | +0,0034 | 0,11 / 0,30 / 0,40 |
| inp | 7,0 | 0,0488 | 0,0425 (87%) | +0,0053 | +0,0065 | 0,14 / 0,34 / 0,38 |
| pin | 12,3 | 0,0297 | 0,0273 (92%) | +0,0047 | +0,0064 | 0,11 / 0,25 / 0,31 |
| pni | 51,8 | 0,0180 | 0,0223 (124%) | −0,0045 | −0,0043 | 0,32 / 0,19 / 0,23 |

- **Vết đủ**: giữ-chỉ-top-10 ở mọi biến tồn tại giữ 69–92% MRR ở chuỗi và `up`/`inp`/`pin`, và **tăng** MRR ở `ip` (+60%), `pi` (+9%), `pni` (+24%). Tăng là hiệu ứng làm sắc tập trung gian (cắt đuôi độ thuộc nhỏ), cùng họ với M0a; chỉ ghi là quan sát, không kiểm riêng (như D56). Top-1 đổi ở 60–90% truy vấn dù MRR đáp án khó gần giữ nguyên: đuôi tập trung gian quyết định thứ hạng ở đỉnh bảng nhiều hơn quyết định hạng của đáp án khó.
- **Vết cần**: xóa top-10 làm MRR giảm nhiều nhất 0,013 điểm (`ip`) và **tăng** ở `pi`, `up`, `inp`, `pin`; xóa ngẫu nhiên 10 thực thể trong tập rõ cho kết quả tương tự (chênh xóa − ngẫu nhiên từ −0,013 đến −0,0002, âm ở 9/9 loại nhưng không có ý nghĩa). Cơ chế nhất quán với F1 và D60: đáp án khó cần một cạnh valid mà mô hình chưa thấy, nên điểm của nó phần lớn không đi qua các thực thể trung gian độ thuộc cao (những thực thể này dẫn tới đáp án train đã bị lọc hoặc tới đáp án phổ biến); bỏ chúng bớt cạnh tranh cho đáp án khó. Vết top-10 vì vậy **đủ để tái tạo quyết định nhưng không phải nguyên nhân đặc thù** của hạng đáp án khó.
- `crisp` cho thấy top-10 che phủ tập rõ ở `2p`/`ip`/`inp` (≤ 10) nhưng chỉ là một phần nhỏ ở `up` (366), `pi` (88), `pni` (52), `3p`/`4p` (41–49): với các loại này "top-10 hiển thị" cắt bỏ phần lớn tập mờ, giải thích grounded@10 thấp hơn ở `3p`/`4p`.

**So với kỳ vọng D62 (9)**: (a) đạt ở 8/9 loại có biến tồn tại (`pni` suy biến); (b) đạt (`2p` > `3p` > `4p`); (c) vế "xóa top-10 sụt nhiều hơn xóa ngẫu nhiên" đúng dấu ở 9/9 nhưng chênh ≤ 0,013 và ở 4 loại cả hai đều tăng MRR, nên **không coi là xác nhận**; vế "giữ-chỉ giữ ≥ 80% MRR" đạt 6/9 (trượt `3p` 77%, `4p` 69%, `up` 79,5%). Kết luận cho khóa luận: vết top-k của tầng 2 có nền tảng tốt với truy vấn 2 bước (grounded@10 ≈ 0,8, sàn 0,02) và giảm nhanh theo độ sâu; phép thử can thiệp cho thấy vết đủ nhưng không cần, và đối chứng ngẫu nhiên là bắt buộc để không đọc nhầm mức sụt khi xóa top-k thành bằng chứng trung thực.

### 5.5. Kiểm thủ công 50 vết (D62 (7); `scripts/trace_audit_sample.py`, `scripts/trace_audit_report.py`, `results/trace/audit/`; **người dùng đã duyệt 50/50**, 2026-11-05)

- Mẫu: 50 truy vấn phân tầng theo 9 loại có biến tồn tại (6 cho `2p 3p 4p ip pi`, 5 cho `up inp pin pni`), seed 20261105, đáp án khó tốt nhất; mỗi vết kèm DAG có tên, top-5 mỗi nút, đường đi `ground` (trên train + valid; 36 qua top-5, 14 có dẫn xuất nhưng ngoài top-5) và đoạn 10-K đầy đủ của 120 cạnh trên đường đi (`sample_seed20261105.md`, 0,5 MB).
- Nhãn nháp: 5 tác tử Claude, mỗi tác tử 10 vết, đọc đủ đoạn, mỗi cạnh một câu trích hoặc lý do "không ủng hộ" (`sample_seed20261105.tsv`: `label_draft`, `edges_supported`, `unsupported_edges`, `quote_draft`, `reason_draft`); Claude chính kiểm lại đủ đoạn 3 vết ranh giới (`claude_check`). Nhãn nhất quán với quy tắc D62 (7) ở 50/50 dòng.
- Kết quả nháp (`summary.md`): **correct 19, partially_correct 28, incorrect 3**; tỉ lệ correct 0,38 [Wilson 95% 0,26; 0,52]; đường đi mà **mọi** cạnh được đoạn 10-K ủng hộ: 23/50 (0,46; với đường 2–4 cạnh, tương ứng khoảng 0,7–0,8 mỗi cạnh, cùng mức với 0,65 nghiêm của D22 và 0,62 cạnh thân đúng của mục 3.5). Theo loại: `pni` 5/5 correct, `ip` 4/6, `2p` 3/6, `pi` 3/6, `up` 2/5, `3p` 1/6, `inp` 1/5, `4p` 0/6, `pin` 0/5.
- **Sau khi người dùng duyệt** (`label_final`, `note`; danh sách sửa của người dùng `check2.tsv` ở gốc repo, không commit): đổi **7/50** nhãn, giữ 2 nhãn kèm ghi chú. Năm vết `partially_correct` → `incorrect` vì dẫn xuất vô nghĩa do lỗi thực thể ở nút cầu nối hoặc đáp án (`4p#72038` gộp `company:magna`, `4p#72753` qua `fintechs`, `4p#73086` qua `private label brand`, `4p#74729` gộp `event:separation transaction`, `up-DNF#67455` đáp án `community masthead`), cùng quy tắc với `3p#10740` của bản nháp; hai vết `correct` → `partially_correct` vì cạnh chỉ được ủng hộ gián tiếp (`ip#26749` dòng mục lục hợp đồng thuê, `pi#33985` McGriff suy từ bảng tài sản vô hình). Quy tắc người duyệt áp dụng: **dẫn xuất vô nghĩa do thực thể chung chung hoặc gộp nhầm thì `incorrect`, dù từng cạnh có thể đúng**.
- **Kết quả cuối** (`summary.md`): **correct 17, partially_correct 25, incorrect 8**; tỉ lệ correct **0,34 [Wilson 95% 0,22; 0,48]**; mọi cạnh được ủng hộ 23/50. Theo loại (correct/partially/incorrect): `pni` 5/0/0, `2p` 3/3/0, `ip` 3/3/0, `pi` 2/4/0, `up` 2/2/1, `3p` 1/4/1, `inp` 1/3/1, `pin` 0/5/0, **`4p` 0/1/5**. Qua top-5: 17/16/3; ngoài top-5: 0/9/5. Vết 4 bước gần như luôn hỏng vì đường dài đi qua nút cầu nối chung chung hoặc gộp nhầm: chất lượng vết giảm theo độ dài đường, cùng chiều với grounded@10 của 5.4 (`2p` 0,84 → `4p` 0,29).
- Lỗi lặp lại trong các vết chưa đủ: (i) `depends_on` gán cho yếu tố rủi ro (bão, dịch bệnh, bầu cử: đúng ra là `impacted_by`); (ii) cạnh trích từ bảng không ngữ cảnh (bảng viết tắt, nhóm so sánh lương, mục lục phụ lục, bảng số cơ sở); (iii) thực thể chung chung làm nút trung gian hoặc đáp án (`fintechs`, `private label brand`, `co-documentation agent`, `hotel`, `community masthead`); (iv) gộp hai thực thể khác nhau (`company:magna`, `event:separation transaction`) tạo dẫn xuất vô nghĩa dù từng cạnh đúng; (v) đường đi quay về điểm neo (`3p`, `4p`) làm truy vấn nhiều bước thành tra cứu một bước. Ba vết `sai`: không cạnh nào được ủng hộ hoặc đáp án là thực thể chung chung.
- Khóa luận ghi "nhãn nháp do Claude, người viết duyệt toàn bộ 50/50 (có công cụ AI hỗ trợ đọc), đổi 7 nhãn". Bản nháp: correct 19, partially_correct 28, incorrect 3.

## 6. Bước 3: câu hỏi → DSL (D63; `docs/dsl.md`, `results/finlogicqa/en_v1/`)

### 6.1. Thành phần

- DSL = EBNF Phụ lục C của thầy, thực thể là tên bề mặt; bộ biên dịch về cây truy vấn (tầng 1 và tầng 2 dùng chung); `src/finhrm/queries/dsl.py`, test `tests/test_dsl.py` (đi vòng truy vấn → văn bản → truy vấn và thực thi trùng tầng 1 cho 15 cấu trúc; `pni` không viết được).
- Nối thực thể: `src/finhrm/queries/linker.py`; tên hiển thị 556 công ty nộp từ Wikipedia (`scripts/build_display_names.py`). Đồng âm hoàn toàn trong KG chọn theo bậc trên train.
- FinLogicQA EN v1 phần (a): `scripts/finlogicqa_build.py`, 270 câu mẫu (9 loại × 30 truy vấn valid đã lọc theo D63 (4)) + 9 ví dụ few-shot (train; `ip pi 2u up` không có trong train BetaE nên sinh trên đồ thị train bằng `sampler.ground`). Dữ liệu ở `data/finlogicqa/en_v1/` (không commit, sinh lại được).
- LLM: llama.cpp b12121 (bản Windows CUDA 12.4), `Qwen3-8B-Q4_K_M.gguf` (`Qwen/Qwen3-8B-GGUF` rev `7c41481f`, sha256 `d98cdcbd…5785`), tắt suy nghĩ, tham lam, GBNF; `scripts/nl2dsl_run.py` (cache theo hash yêu cầu ở `data/cache/nl2dsl/`). RTX 4060 laptop: 270 câu trong 3 phút (khoảng 0,6 s/câu kể cả prompt few-shot).
- Đo: `scripts/nl2dsl_eval.py` (CPU), `scripts/nl2dsl_e2e.py` (GPU, B2 một lượt, luật tắt D61).
- Vòng kiểm tra DSL (D67): `src/finhrm/queries/checker.py`, `scripts/nl2dsl_run.py --checker`; báo nhầm trên train `scripts/nl2dsl_checker_train_fa.py`; so hai dòng `scripts/nl2dsl_compare.py` (mục 6.3).

### 6.2. Kết quả trên 270 câu mẫu (2026-11-05)

| loại | hợp lệ | khớp chính xác | khớp so với oracle | khớp cấu trúc | nối thực thể | khớp thực thi (train + valid) |
|---|---|---|---|---|---|---|
| `1p` | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 |
| `2p` | 0,93 | 0,60 | 0,60 | 0,60 | 1,00 | 0,60 |
| `3p` | 0,63 | 0,13 | 0,13 | 0,13 | 1,00 | 0,13 |
| `2i` | 1,00 | 0,97 | 0,97 | 0,97 | 1,00 | 0,97 |
| `3i` | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 |
| `ip` | 0,93 | 0,67 | 0,70 | 0,70 | 0,98 | 0,67 |
| `pi` | 0,77 | 0,50 | 0,50 | 0,50 | 1,00 | 0,50 |
| `2u` | 0,90 | 0,80 | 0,80 | 0,80 | 1,00 | 0,80 |
| `up` | 1,00 | 0,33 | 0,40 | 0,40 | 0,92 | 0,43 |
| **tất cả** | **0,91** | **0,67** | **0,68** | **0,68** | **0,99** | **0,68** |

DSL chuẩn qua cùng bộ nối khớp chính xác 0,978 (6 điểm neo đồng âm, ví dụ `sector:information` / `goods:information`): đó là trần của bộ nối, không phải lỗi LLM. Nối thực thể gần như hoàn hảo vì câu mẫu chép nguyên tên; câu người viết (phần (c)) mới đo được bước này.

**Phân loại 87 câu sai** (so với oracle): đảo chiều đối số 42 (ví dụ "entities that have a stake in X" viết `has_stake_in(X, Y)`; dồn ở `up` 15, `2p` 8, `3p` 7, `pi` 6), không hợp lệ 25 (19 ràng buộc ngữ nghĩa, chủ yếu quên khai báo biến sau ∃, dồn ở `3p` 10; 6 không phải cây), sai cấu trúc 13, sai quan hệ 7 (ví dụ `impacts` thay `impacted_by`). Lỗi tăng theo số biến trung gian: `1p`, `3i` không sai câu nào, `3p` sai 26/30. Ngữ pháp GBNF bảo đảm cú pháp nhưng không bảo đảm khai báo biến; không sửa prompt hay ngữ pháp sau khi thấy số này (mọi thay đổi là lượt mới, ghi quyết định trước).

**Đầu-cuối tầng 2** (`e2e_B2.md`, MRR đáp án khó, lọc theo đáp án dễ của câu chuẩn; câu không biên dịch được RR = 0):

| chế độ | `1p` | `2p` | `3p` | `2i` | `3i` | `ip` | `pi` | `2u` | `up` | TB |
|---|---|---|---|---|---|---|---|---|---|---|
| truy vấn chuẩn | 0,059 | 0,030 | 0,033 | 0,446 | 0,576 | 0,069 | 0,105 | 0,030 | 0,073 | 0,158 |
| DSL chuẩn qua bộ nối | 0,059 | 0,030 | 0,033 | 0,446 | 0,576 | 0,054 | 0,105 | 0,030 | 0,073 | 0,156 |
| DSL do Qwen3-8B sinh | 0,059 | 0,017 | 0,004 | 0,429 | 0,576 | 0,068 | 0,099 | 0,029 | 0,042 | 0,147 |

Mất 1,1 điểm MRR trung bình, nhỏ chỉ vì tầng 2 vốn ở gần sàn đúng các loại mà LLM sai nhiều (chuỗi, `up`); không được đọc là "bộ phân tích đủ tốt". Recall đáp án khó của tầng 1 (đồ thị train) ≈ 0,002 ở cả hai chế độ, như hệ quả D15 (mục 3.4).

### 6.3. Vòng kiểm tra DSL (D67; `src/finhrm/queries/checker.py`, `results/finlogicqa/en_v1/d67_checker.{json,md}`, 2026-11-05)

Ý tưởng được đề xuất **sau khi thấy phân loại lỗi ở mục 6.2 trên chính 270 câu này**, nên mức cải thiện dưới đây là lạc quan; phần (c) (54 câu người viết) và câu tiếng Việt mới là kiểm tra không thiên lệch.

- **Cách làm:** mỗi DSL qua bốn phép kiểm theo thứ tự (cú pháp → ngữ nghĩa Phụ lục C → biên dịch thành cây → chiều quan hệ). Chiều quan hệ dùng phạm vi đầu/đuôi trên train (họ nút chiếm ≥ 1% và ≥ 20 cạnh, quy tắc D59 (2) áp cho cả đầu) và lan truyền họ qua biến; chỉ báo khi họ nguồn nằm ngoài phạm vi **và** đảo lại thì hợp. Lỗi → gửi lại Qwen thông báo cố định theo loại lỗi, có chép nguyên tử bị bắt lỗi; tối đa 2 lần sinh lại. Báo nhầm của phép kiểm chiều trên truy vấn train v1: ≤ 0,035 mỗi loại (`checker_train_false_alarms.md`), nên dùng chế độ lan truyền.
- **Lượt đo duy nhất:** 330 lần gọi LLM (270 lượt đầu trùng bộ đệm D63; 225 câu một lần, 30 câu hai lần, 15 câu ba lần); thời gian gọi LLM trung bình 0,85 s/câu, lớn nhất 4,6 s (D63 một lần gọi: 0,65 s/câu). Lần 1 bị bắt 45 câu: quên khai báo biến 16, chiều quan hệ 20, biến đáp án không có nguyên tử dương 3, không phải cây 6. Đầu ra cuối còn 9 câu có lỗi (chiều 4, không phải cây 4, chưa khai báo 1).

| dòng | hợp lệ | khớp chính xác | khớp thực thi (train + valid) | MRR đầu-cuối B2 |
|---|---|---|---|---|
| **our method** (có vòng kiểm tra) | 0,981 | 0,737 | 0,748 | 0,141 |
| no checker (D63, ablation) | 0,907 | 0,667 | 0,678 | 0,147 |
| oracle DSL (DSL chuẩn qua bộ nối, trần) | 1,000 | 0,978 | 0,989 | 0,156 |
| chênh our method − no checker [KTC 95%] | +0,074 [+0,048; +0,104] | +0,070 [+0,037; +0,104] | +0,070 [+0,037; +0,104] | −0,006 [−0,017; +0,002] |

Bootstrap ghép cặp phân tầng theo loại, 10.000 lần, seed 20261103; chênh là trung bình theo loại.

| khớp chính xác / MRR đầu-cuối | `1p` | `2p` | `3p` | `2i` | `3i` | `ip` | `pi` | `2u` | `up` |
|---|---|---|---|---|---|---|---|---|---|
| our method, khớp | 1,00 | 0,67 | 0,40 | 0,90 | 1,00 | 0,67 | 0,77 | 0,83 | 0,40 |
| no checker, khớp | 1,00 | 0,60 | 0,13 | 0,97 | 1,00 | 0,67 | 0,50 | 0,80 | 0,33 |
| our method, MRR | 0,059 | 0,017 | 0,014 | 0,396 | 0,576 | 0,068 | 0,062 | 0,030 | 0,044 |
| no checker, MRR | 0,059 | 0,017 | 0,004 | 0,429 | 0,576 | 0,068 | 0,099 | 0,029 | 0,042 |

- **Sửa được 22 câu, làm hỏng 3.** Cả 3 câu bị hỏng là **báo nhầm** của phép kiểm chiều trên DSL đúng, điểm neo thuộc họ hiếm ở đầu quan hệ: `partners_with("OCC", Y)` (authority), `supplies("Taquari", Y)` (place), `subject_to("Phmsa", X)` (authority); Qwen nghe theo và đảo lại. Trên DSL chuẩn của 270 câu, phép kiểm báo nhầm 6/270 (0,022), cùng mức với train (chỉ báo, không dùng để chỉnh).
- **Lỗi còn lại** (so với oracle, 87 → 66): đảo chiều 42 → 37 (2 trong đó mới, do báo nhầm), không hợp lệ 25 → 5, cấu trúc/quan hệ 20 → 24 (vài câu sửa xong lỗi khai báo thì lộ lỗi cấu trúc). Đảo chiều giữa hai công ty không phát hiện được bằng họ nút, đúng như D67 (2) đã nói trước.
- **Đầu-cuối không tăng** (−0,006, KTC chứa 0) dù khớp chính xác tăng 7 điểm. Hai nguồn: (i) `2i#4166` bị báo nhầm, RR 1,000 → 0,009, tức −0,033 cho `2i` (một câu RR 1 bằng 0,033 điểm macro khi mỗi loại 30 câu); (ii) ở `pi`, DSL sai của bản không vòng kiểm tra có RR **cao hơn** chính truy vấn chuẩn (`pi#87` 0,867 so với chuẩn 0,169; `pi#186` 0,188 so với 0,042), nên sửa đúng lại làm RR giảm; hai câu `pi` còn sai chuyển sang dạng sai khác có RR thấp hơn (`pi#1020` 0,265 → 0,008; `pi#103` 0,200 → 0,002). Hệ quả cho cách đo: MRR đầu-cuối trên 270 câu là phép đo nhiễu cho bộ phân tích và có thể thưởng cho DSL sai, vì tầng 2 (B2) xếp đáp án khó kém ngay cả với truy vấn đúng (trần 0,158).
- **Kỳ vọng D67 (7):** hợp lệ ≥ 0,96: đạt (0,981); khớp chính xác 0,70–0,75 và cận dưới KTC > 0: đạt (0,737, +0,037); phép kiểm chiều bắt 10–25 câu: đạt (20); phần lớn lỗi đảo chiều còn nguyên: đạt (37/42); `3p` thấp nhất: hòa với `up` (0,40); làm hỏng ≤ 3: đạt (3); đầu-cuối 0,150–0,156: **không đạt** (0,141).
- Theo D67 (8), "our method" vẫn là bản có vòng kiểm tra (đã chốt trước khi chạy). Demo dùng vòng kiểm tra từ nay (`--no_checker` để tắt); kiểm trên bộ đệm: demo trả cùng DSL với lượt đo ở 270/270 câu.

## 7. Bước 4: demo web (D64; `docs/demo.md`)

Máy chủ `http.server` trong container `finhrm-demo` (= `finhrm:0.1` + rapidfuzz), trang HTML/CSS/JS thuần không CDN, LLM là `llama-server` trên máy (cùng prompt và bộ đệm với phép đo D63). Tầng 1 trên cạnh train + closure(a) với dẫn xuất và đoạn 10-K (kho chứng cứ 76.608 cạnh train, không thiếu đoạn nào, `scripts/build_demo_evidence.py`); tầng 2 B2 một lượt, top-10 sau khi loại tầng 1; vết theo nút dùng chung hai tầng. Không dùng cạnh valid/test.

Đã kiểm trên laptop (Edge không giao diện, API): câu ví dụ trả lời trong 0,2 s nếu LLM đã có trong bộ đệm (lần đầu 1,5 s do khởi động kernel tầng 2), câu mới thêm khoảng 1 s; đường dẫn `?qid=…&mode=gold` cho chế độ DSL chuẩn. Một câu tự do thử nghiệm ("Which companies compete with Apple and what do they produce?") cho thấy lỗi thật: Qwen sinh truy vấn hai đích, bộ biên dịch từ chối vì biến không có điểm neo, trang hiện lỗi và cho sửa DSL.

Hệ quả của D64 (4) cần nói khi demo: đáp án tầng 2 theo định nghĩa không có dẫn xuất trên KG đang dùng, nên vết tầng 2 chỉ cho biết mô hình "nghĩ" thực thể nào ở mỗi nút (F2 của mục 5.4: vết đủ nhưng không cần), không phải bằng chứng.

## 8. Mốc LLM so với hệ thống (D66; `results/finlogicqa/en_v1/d66/report.md`, 2026-11-05)

Cùng Qwen3-8B Q4_K_M, cùng llama-server, cùng KG (train + closure(a)), cùng 270 câu FinLogicQA EN (a). Chi tiết thực hiện ghi dưới D66 trước khi chạy (`61b156f`); mã chỉ thử trên 9 câu few-shot train. Đáp án chuẩn = đáp án dễ ∪ khó của truy vấn gốc trên train + valid, tức đo **khai thác KG**, không phải "đúng ngoài đời".

| dòng | P | R | F1 | recall khó | không đáp án | cỡ tập (trung vị) | lần gọi LLM / câu | giây / câu |
|---|---|---|---|---|---|---|---|---|
| **our method** (DSL Qwen + vòng kiểm tra → tầng 1 ∪ top-10 tầng 2) | 0,429 | 0,710 | 0,495 | 0,250 | 5 | 18 | 1,2 | 0,89 |
| no checker (ablation, D63) | 0,403 | 0,661 | 0,453 | 0,250 | 25 | 16 | 1,0 | 0,69 |
| tier 1 only (ablation) | 0,681 | 0,575 | 0,610 | 0,003 | 67 | 8 | 1,2 | 0,85 |
| oracle DSL (trần) | 0,521 | 0,870 | 0,615 | 0,286 | 0 | 24 | 0 | 0,05 |
| Qwen ToG | 0,180 | 0,072 | 0,075 | 0,030 | 28 | 5 | 19,4 | 15,81 |
| Qwen closed-book | 0,059 | 0,038 | 0,038 | 0,037 | 97 | 9 | 1,0 | 2,11 |

Macro theo 9 loại; tập rỗng tính P = R = F1 = 0. Chênh our method − Qwen ToG (bootstrap ghép cặp phân tầng theo loại, 10.000 lần, seed 20261103): **F1 +0,420 [+0,380; +0,459]**, recall khó +0,221 [+0,185; +0,256].

| F1 theo loại | `1p` | `2p` | `3p` | `2i` | `3i` | `ip` | `pi` | `2u` | `up` |
|---|---|---|---|---|---|---|---|---|---|
| our method | 0,633 | 0,505 | 0,342 | 0,456 | 0,331 | 0,519 | 0,514 | 0,712 | 0,440 |
| tier 1 only | 0,900 | 0,595 | 0,371 | 0,672 | 0,355 | 0,582 | 0,663 | 0,816 | 0,537 |
| Qwen ToG | 0,189 | 0,050 | 0,024 | 0,100 | 0,041 | 0,042 | 0,019 | 0,127 | 0,083 |
| Qwen closed-book | 0,052 | 0,032 | 0,003 | 0,118 | 0,006 | 0,006 | 0,027 | 0,047 | 0,050 |

| recall khó theo loại | `1p` | `2p` | `3p` | `2i` | `3i` | `ip` | `pi` | `2u` | `up` |
|---|---|---|---|---|---|---|---|---|---|
| our method | 0,122 | 0,056 | 0,025 | 0,633 | 0,927 | 0,060 | 0,209 | 0,047 | 0,173 |
| Qwen ToG | 0,033 | 0,003 | 0,000 | 0,067 | 0,111 | 0,003 | 0,000 | 0,017 | 0,033 |

- **Kỳ vọng D66 (4):** (iii) > (ii) ở `2p 3p ip pi up` về F1 và recall khó: đạt ở cả 5 loại; (ii) ngang hoặc hơn ở `1p`: **không** (0,189 so với 0,633); (i) dưới 0,1 F1: đạt (0,038); (iii) nhanh hơn (ii) ít nhất 10 lần: đạt (0,89 s so với 15,8 s, 17,8 lần; 1,2 so với 19,4 lần gọi).
- **ToG:** 85 câu dừng vì LLM báo đủ, 183 câu đi hết độ sâu 3, 2 câu hết ứng viên; không câu nào chạm trần 40 lần gọi (tối đa 34). Điểm neo đúng (chứa ít nhất một điểm neo của truy vấn gốc) ở 250/270 câu, nên điểm thấp không do khâu nối. Trung bình 5,2 đáp án mỗi câu.
- **Đọc đúng mức:** khoảng cách F1 lớn chủ yếu là **thực thi chính xác trên KG so với tìm chùm do LLM dẫn**: tầng 1 lấy trọn đáp án dễ theo cấu trúc, còn ToG chỉ giữ 3 nhánh, rút 5 trong ≥ 20 láng giềng và trả tối đa 10 tên, trong khi tập chuẩn có tới 50 đáp án. Bảng này cho thấy hệ thống khai thác KG tốt hơn nhiều so với để LLM tự đi trên KG, không cho thấy hệ thống "hiểu tài chính" hơn LLM. Recall khó (ngoài KG đang dùng) là phép so công bằng hơn: 0,250 so với 0,030, nhưng phần lớn đến từ phép giao `2i`/`3i` của B2; ở chuỗi (`2p 3p ip`) cả hai đều gần 0.
- **Tầng 2 đổi F1 lấy recall khó:** tier 1 only có F1 0,610 (cao hơn our method 0,495) nhưng recall khó 0,003; thêm 10 dự đoán tầng 2 đưa recall khó lên 0,250 và kéo precision xuống 0,681 → 0,429. Đúng như cách trình bày hai tầng (D62 (2), D64): tầng 2 là giả thuyết, không trộn với đáp án có dẫn xuất.
- **Vòng kiểm tra (D67) ở thước đo tập:** F1 0,453 → 0,495, số câu không đáp án 25 → 5; recall khó không đổi (0,250).
- Đóng sách: 97/270 câu trả "None"; tên tự do nối mờ vào KG nên precision rất thấp. Bất lợi về tên đã ghi trong D66 (1).

## 9. Loại phủ định, không có ví dụ few-shot (D68; `results/finlogicqa/en_v1/*_neg*`, `d68_checker_neg.md`, `d66/report_neg.md`, 2026-11-05)

120 câu valid (`2in 3in inp pin`, 30 mỗi loại, cùng bộ lọc D63, file riêng `questions_neg.jsonl`); prompt 9 ví dụ của D63 **không có ví dụ phủ định** (người dùng chọn), vòng kiểm tra D67 không sửa; câu hỏi từ mẫu "not among" có sẵn của D63. D68 ghi trước khi rút mẫu (`3b89eea`).

**Bộ phân tích:**

| dòng | hợp lệ | khớp chính xác | `2in` | `3in` | `inp` | `pin` | MRR đầu-cuối B2 |
|---|---|---|---|---|---|---|---|
| our method (có vòng kiểm tra) | 0,983 | 0,800 | 0,967 | 0,933 | 0,633 | 0,667 | 0,064 |
| no checker | 0,950 | 0,758 | 0,967 | 0,933 | 0,500 | 0,633 | 0,060 |
| oracle DSL | 1,000 | 1,000 | | | | | 0,065 |

Chênh (bootstrap ghép cặp phân tầng, 10.000 lần): hợp lệ +0,033 [+0,008; +0,067], khớp chính xác +0,042 [+0,008; +0,083], MRR +0,003 [+0,000; +0,007]. Vòng kiểm tra: 12 câu bị bắt ở lần 1 (chiều 6, khai báo 3, cây 2, phủ định qua biến 1), 137 lần gọi; sửa 5, làm hỏng 0; báo nhầm trên DSL chuẩn 1/120.

**Lỗi còn lại (24 câu, so với DSL chuẩn):** đảo chiều 10, cấu trúc/quan hệ 12, không hợp lệ 2; **không câu nào bỏ ¬ hay đặt ¬ sai nguyên tử**. Lỗi dồn ở `inp`/`pin` (biến trung gian), giống phần (a).

**Mốc LLM (D66 trên 120 câu):**

| dòng | P | R | F1 | recall khó | không đáp án | lần gọi / câu | giây / câu |
|---|---|---|---|---|---|---|---|
| our method | 0,461 | 0,742 | 0,544 | 0,141 | 2 | 1,1 | 0,99 |
| no checker | 0,432 | 0,702 | 0,513 | 0,133 | 6 | 1,0 | 0,86 |
| tier 1 only | 0,767 | 0,685 | 0,707 | 0,021 | 19 | 1,1 | 0,94 |
| oracle DSL | 0,545 | 0,862 | 0,647 | 0,136 | 0 | 0 | 0,06 |
| Qwen ToG | 0,168 | 0,055 | 0,068 | 0,017 | 29 | 21,9 | 19,0 |
| Qwen closed-book | 0,019 | 0,009 | 0,010 | 0,005 | 75 | 1,0 | 2,8 |

Chênh our method − Qwen ToG: F1 +0,476 [+0,424; +0,526], recall khó +0,123 [+0,070; +0,179]. F1 theo loại (our method / ToG): `2in` 0,736 / 0,102, `3in` 0,454 / 0,042, `inp` 0,453 / 0,056, `pin` 0,532 / 0,071. ToG: 110/120 câu đi hết độ sâu 3, chỉ 10 câu LLM báo đủ; không câu nào chạm trần (tối đa 32 lần gọi).

- **Kỳ vọng D68 (4):** hợp lệ ≥ 0,85: đạt (0,983); khớp chính xác 0,30–0,60: **sai, cao hơn** (0,800); lỗi chính là bỏ/đặt sai ¬: **sai** (0 câu); vòng kiểm tra tăng hợp lệ: đạt (+0,033); ToG và đóng sách F1 < 0,1: đạt (0,068 / 0,010); our method hơn ToG cả 4 loại: đạt; recall khó < 0,15: đạt (0,141).
- **Đọc đúng mức:** mẫu câu viết rõ "entities that are not among the …", nên phủ định ở đây dễ nhận ra; đây là bằng chứng yếu cho việc Qwen hiểu phủ định trong câu tự nhiên. Kiểm thật cần câu người viết. Tầng 2 (B2) yếu ở phủ định (trần MRR 0,065), nên recall khó chủ yếu từ `3in` (0,347). Như phần (a), tầng 2 đổi F1 (0,707 → 0,544) lấy recall khó (0,021 → 0,141).

## 10. Phần (c): câu hỏi người viết (D65; `results/finlogicqa/en_v1/human_c/`, `*_c*`, `d66/report_c.md`, 2026-11-05)

54 câu tiếng Anh tự nhiên do người dùng viết cho 54 truy vấn của phần (a) (6 mỗi loại, D65 (1)); 8 câu được người dùng chỉnh sau khi Claude kiểm nghĩa với DSL chuẩn (ghi chú dưới D65). Cùng prompt 9 ví dụ, cùng vòng kiểm tra D67, chạy một lần; ghi chú và kỳ vọng commit trước khi chạy (`47669c4`, `4710f88`).

**So cặp trên cùng 54 truy vấn** (`human_c/paired_ac.md`; trung bình theo loại, bootstrap ghép cặp phân tầng, 10.000 lần):

| dòng | thước đo | (a) câu mẫu | (c) câu người viết | (c) − (a) [KTC 95%] |
|---|---|---|---|---|
| our method | hợp lệ | 0,981 | 0,907 | −0,074 [−0,148; 0,000] |
| our method | khớp chính xác | 0,667 | 0,481 | **−0,185 [−0,296; −0,074]** |
| our method | khớp thực thi (train + valid) | 0,704 | 0,500 | −0,204 [−0,315; −0,093] |
| our method | MRR đầu-cuối B2 | 0,191 | 0,127 | −0,064 [−0,127; −0,015] |
| our method | F1 (D66) | 0,495 | 0,377 | −0,118 [−0,192; −0,043] |
| our method | recall khó (D66) | 0,259 | 0,188 | −0,071 [−0,130; −0,012] |
| Qwen ToG | F1 | 0,066 | 0,086 | +0,020 [−0,003; +0,044] |
| Qwen closed-book | F1 | 0,046 | 0,073 | +0,027 [+0,001; +0,057] |

- **Theo loại** (khớp chính xác của our method trên (c)): `1p` 1,00, `2p` 0,67, `3p` 0,00, `2i` 0,83, `3i` 0,50, `ip` 0,17, `pi` 0,00, `2u` 0,83, `up` 0,33. Hai loại có biến trung gian sâu (`3p`, `pi`) không đúng câu nào.
- **Lỗi** (so với DSL chuẩn qua bộ nối; cùng 54 truy vấn): (a) 15 câu sai (đảo chiều 9, cấu trúc/quan hệ 5, không hợp lệ 1); (c) 27 câu sai (cấu trúc/quan hệ **13**, đảo chiều 7, không hợp lệ 5, thực thể 2). Câu tự nhiên làm Qwen chọn sai quan hệ hoặc dựng sai cấu trúc, chứ không làm hỏng khâu nối: nối thực thể trên câu khớp cấu trúc 0,979 ở (c) so với 0,958 ở (a), dù tên đã rút gọn (Philip Morris, Merck, AMD, AIG, Corning).
- **Vòng kiểm tra trên (c):** hợp lệ 0,833 → 0,907 (+0,074 [+0,019; +0,130]); khớp chính xác 0,463 → 0,481 (+0,019, KTC chứa 0); sửa 2, làm hỏng 1; báo nhầm trên DSL chuẩn 1/54. Lần 1 bị bắt 13 câu (không phải cây 6, chiều 4, khai báo 3); 4 câu vẫn không phải cây sau 2 lần sinh lại.
- **D66 trên (c)** (`d66/report_c.md`): F1 our method 0,377, no checker 0,348, tier 1 only 0,461, oracle DSL 0,645, Qwen ToG 0,086, Qwen đóng sách 0,073; recall khó 0,188 / 0,188 / 0,003 / 0,302 / 0,019 / 0,056. Our method vẫn hơn ToG nhiều, nhưng khoảng cách hẹp lại (0,29 so với 0,42 ở phần (a)); câu tự nhiên giúp hai mốc LLM một chút.
- **Kỳ vọng ghi trước (ghi chú D65):** khớp chính xác giảm 0,10–0,30: đạt (−0,185); nối thực thể giảm còn 0,85–0,95: **sai** (giữ 0,98); vòng kiểm tra giữ hoặc tăng hợp lệ: đạt; our method hơn ToG về F1: đạt.
- **Đọc đúng mức:** 54 câu, một người viết, 6 câu mỗi loại nên số theo loại rất nhiễu. Kết luận chắc: số trên câu mẫu (mục 6.2, 6.3) lạc quan khoảng 0,19 điểm khớp chính xác; điểm yếu của bộ phân tích là truy vấn có biến trung gian (`3p`, `pi`, `ip`) diễn đạt tự nhiên, không phải tên thực thể.

## 11. Chọn ví dụ few-shot theo câu hỏi và chế độ suy nghĩ (D70; `results/finlogicqa/en_v1/d70/`, 2026-11-06)

Kho 180 câu tự nhiên do Claude viết trên truy vấn train (`d70/pool.csv`); với mỗi câu hỏi, 8 ví dụ giống nhất (Qwen3-Embedding-0.6B, che tên) thêm sau 9 ví dụ cố định (dòng **R**); dòng phụ bật suy nghĩ Qwen3 (hai lượt gọi, GBNF ở lượt trả lời; **F+T**, **R+T**). **F** = our method D67. Cấu hình chọn trên dev ((a) + (c), phủ định làm hàng rào; `d70/dev_log.md`), đóng băng ở `bba1fa4`; tập kiểm tra 40 câu người dùng viết trên truy vấn valid chưa dùng (`2p 3p ip pi up`, 8 mỗi loại), chạy một lần (`d70/test/compare_d70.md`, `f1_d70.md`, `e2e_B2_d70.md`).

| dòng (có vòng kiểm tra) | hợp lệ | khớp chính xác | `2p` | `3p` | `ip` | `pi` | `up` | giây / câu |
|---|---|---|---|---|---|---|---|---|
| F (our method, D67) | 0,950 | 0,425 | 0,62 | 0,12 | 0,50 | 0,25 | 0,62 | 1,1 |
| R (chọn ví dụ) | 0,950 | 0,500 | 0,62 | 0,12 | 0,62 | 0,50 | 0,62 | 1,2 |
| F+T (suy nghĩ) | 1,000 | 0,650 | 0,75 | 0,62 | 0,38 | 0,62 | 0,88 | 17,6 |
| R+T | 0,975 | 0,775 | 1,00 | 0,50 | 0,62 | 0,88 | 0,88 | 20,9 |
| oracle DSL (trần) | 1,000 | 0,975 | 1,00 | 1,00 | 0,88 | 1,00 | 1,00 | – |

Không vòng kiểm tra: F 0,375, R 0,425. Chênh khớp chính xác (bootstrap ghép cặp phân tầng theo loại, 10.000 lần, seed 20261103):

| chênh | giá trị [KTC 95%] | câu chỉ dòng đầu đúng / chỉ dòng sau đúng |
|---|---|---|
| **R − F (so chính)** | **+0,075 [−0,100; +0,250]** | 8 / 5 |
| F+T − F | +0,225 [+0,050; +0,400] | 13 / 4 |
| R+T − R | +0,275 [+0,150; +0,400] | 11 / 0 |
| R − (F+T) | −0,150 [−0,350; +0,025] | 6 / 12 |

- **Quy tắc D70 (8): không đạt** (cần ≥ +0,05 và cận dưới > 0). D67 vẫn là our method; demo không đổi.
- **Dev so với test:** R − F trên (c) là +0,241, trên tập kiểm tra +0,075. Phần lớn lợi của kho trên dev đến từ việc kho được viết sau khi thấy lỗi (c) (D70 (0)); trên câu mới, kho chỉ giúp `pi` và `ip`.
- **Chế độ suy nghĩ là thay đổi có lợi rõ nhất:** F+T − F và R+T − R đều có cận dưới > 0; R+T không làm hỏng câu nào R đúng (11 / 0) và là dòng tốt nhất (0,775, cách trần 0,20). Suy nghĩ sửa được `3p` (0,12 → 0,50–0,62), loại mà kho không giúp. Giá: chậm 17–20 lần (17–21 s/câu trên RTX 4060 laptop). Theo D70 (8), dòng này không thay our method; dùng nó cần quyết định mới.
- **Cả hệ thống** (D66, F / R / oracle): F1 0,410 / 0,455 / 0,654, R − F +0,045 [−0,041; +0,134]; recall khó 0,099 / 0,124 / 0,176. MRR đầu-cuối B2 (chỉ báo): 0,060 / 0,099 / 0,107 (truy vấn chuẩn 0,109). Dòng suy nghĩ không đo F1 (không có trong D70 (7)).
- **Kỳ vọng ghi trước:** F 0,20–0,40: sai (0,425); R − F từ +0,10 đến +0,30: sai (+0,075); khả năng cận dưới > 0 khoảng 70%: không xảy ra; F+T − F từ +0,05 đến +0,25: đạt (+0,225); R+T − R từ −0,05 đến +0,15: sai (+0,275, lớn hơn); `3p`, `pi` thấp nhất ở R: một phần (`3p` 0,12 thấp nhất, `pi` 0,50); nối thực thể ≥ 0,90: đạt (0,94–0,96).
- **Sai sót quy trình** (ghi dưới D70): lượt kiểm tra khởi chạy trước khi CSV và ghi chú được commit (lỗi backtick trong lệnh shell); cùng mã đóng băng, cùng 40 câu, chạy một lần. Lệnh lỗi đó đáng lẽ ghi toàn bộ đầu ra vào `docs/decisions.md` khi lượt chạy kết thúc; Claude chặn trước bằng cách tạm làm hỏng đuôi file, sau đó khôi phục (file trùng commit).
- **Đọc đúng mức:** 40 câu, một người viết, 8 câu mỗi loại nên số theo loại rất nhiễu; dòng suy nghĩ dùng lấy mẫu (temperature 0,6, seed 0), chỉ một lượt.

## 12. Đầu dừng ở tầng ký hiệu (D72; `results/finlogicqa/en_v1/d72/`, 2026-11-06)

Câu hỏi: thay quy tắc gộp cứng "tầng 1 ∪ top-10 tầng 2" (D62 (2)) bằng một quyết định theo từng truy vấn k ∈ {0, 3, 10} (k = 0 = dừng ở tầng ký hiệu), lấy ý tưởng từ ACT đặt ở cấp hệ thống. Đầu dừng = hồi quy logistic trên loại truy vấn, |tầng 1|, phân bố điểm tầng 2 (D72 (2)); đối chứng: k = 10 cố định, k = 0, hằng số theo loại, oracle theo truy vấn. Dữ liệu: 3.900 truy vấn valid (13 loại, không trùng (a)/(c)/phủ định/D70), 150/50/100 mỗi loại train/gate-dev/test, DSL chuẩn; thêm 40 câu D70 và 54 câu (c) với DSL của our method (D67). Dump một lần (`scripts/d72_dump.py`, 3 phút GPU laptop), đầu dừng `scripts/d72_gate.py` (λ = 0,01 chọn trên gate-dev).

| dòng (valid test, 1.300, DSL chuẩn) | P | R | F1 | recall khó |
|---|---|---|---|---|
| k = 10 cố định (quy tắc hiện tại) | 0,530 | 0,842 | 0,620 | 0,217 |
| k = 0 (chỉ tầng ký hiệu) | 0,883 | 0,752 | 0,803 | 0,002 |
| hằng số theo loại (k = 0 trừ `3i` = 3) | 0,873 | 0,780 | 0,808 | 0,043 |
| **đầu dừng** (chọn 0/3/10: 1.212/63/25) | 0,899 | 0,789 | 0,822 | 0,038 |
| oracle theo truy vấn (trần) | 0,898 | 0,808 | 0,829 | 0,062 |

Chênh F1 (bootstrap ghép cặp phân tầng theo loại): đầu dừng − k = 10 **+0,202 [+0,194; +0,209]**; đầu dừng − hằng số theo loại +0,013 [+0,010; +0,017]; hằng số − k = 10 +0,189 [+0,181; +0,197]; recall khó đầu dừng − k = 10 −0,179 [−0,196; −0,162].

- **Tiêu chí D72 (6):** (a) đạt, (b) đạt, **(c) trượt** (recall khó 0,038 < 0,002 + 0,05) → **không nhận đầu dừng**; hằng số theo loại qua (a) → quy tắc ghi trước chỉ định **nhận hằng số theo loại** làm quy tắc gộp. Việc áp dụng chờ người dùng xác nhận, vì D72 do Claude soạn chi tiết và hệ quả là hệ thống gần như chỉ còn tầng ký hiệu (k = 0 ở 12/13 loại). **Người dùng quyết sau đó (ghi chú D72, 2026-11-07): our method giữ k = 10**, các bảng báo kèm k = 0 và hằng số theo loại.
- **Đọc đúng mức:** theo F1 với đáp án chuẩn = dễ ∪ khó, 10 dự đoán của tầng 2 phần lớn sai (P 0,53) nên bỏ chúng đi là lợi lớn; cái mất là recall đáp án khó 0,217 → 0,043, tức phần "tìm đáp án ngoài KG" của tầng nơ-ron gần như biến mất. Đầu dừng học được đúng điều đó: chọn k = 0 ở 93% truy vấn; hơn hằng số theo loại chỉ +0,013, đúng bài học M0a/D41/D44 (quyết định theo truy vấn thêm rất ít so với hằng số). Trần oracle theo truy vấn cũng chỉ 0,829, nên không có đầu quyết định nào vừa giữ F1 vừa giữ recall khó: hai mục tiêu xung đột vì tầng 2 (B2) yếu, không phải vì đầu dừng.
- **Điều kiện thật (DSL our method):** D70 40 câu: F1 k = 10 0,410, k = 0 0,427, đầu dừng 0,444 (+0,035 [−0,035; +0,098] so với k = 10), recall khó 0,099 → 0,001; (c) 54 câu: 0,377 / 0,461 / 0,498 (+0,121 [+0,083; +0,158]), recall khó 0,188 → 0,040. Cùng hình thái với valid.
- **Kỳ vọng D72 (7):** k = 10 ≈ 0,45–0,55: sai (0,620); k = 0 ≈ 0,55–0,65: sai (0,803; valid 13 loại có DSL chuẩn dễ hơn (a)); hằng số chọn k = 0 ở đa số loại: đạt (12/13; nhưng k > 0 không rơi vào `ip`, `up`, phủ định mà vào `3i`); đầu dừng hơn hằng số 0,00–0,03: đạt (+0,013); recall khó 0,05–0,15: sai (0,038); xác suất cả ba đạt 25%: không xảy ra; D70 cùng dấu, KTC chứa 0: đạt.
- **Vai trò của H từ đây:** quyết định "chạy tiếp tầng nơ-ron không" là có thật và đo được, nhưng câu trả lời tốt nhất gần như là hằng số ("không"), nên không cần một mô-đun học để đưa ra nó. Đây là lần thứ tư (sau M0a, D41, D44) quyết định theo truy vấn không hơn hằng số theo loại một cách đáng kể.

## 13. Câu hỏi tiếng Việt trên KG tiếng Anh (D75; `results/finlogicqa/vi_v1/`, 2026-11-06/07; tập kiểm tra xong 2026-11-07)

Phạm vi: câu hỏi tiếng Việt → DSL → hệ thống D67 không đổi (KG, hai tầng, DSL, GBNF, bộ nối, vòng kiểm tra). Không dựng FinKG-VN.

### 13.1. Thành phần

- **F-vi** (cấu hình chính, chọn trên dev): prompt D67, chỉ đổi dòng tên thực thể ("Write entity names in English as they would appear in a knowledge graph built from 10-K filings (e.g. "Trung Quốc" → "China"); keep company names, tickers and abbreviations as written.") và 9 ví dụ cố định dịch tiếng Việt (`fewshot_vi.csv`, Claude dịch; kiểm bỏ-một trên train: 6/9 → 9/9 sau khi sửa 3 bản dịch, ghi dưới D75). `src/finhrm/queries/nl2dsl.py` (`lang="vi"`), `scripts/nl2dsl_run.py --lang vi`. Đường tiếng Anh không đổi (270/270 câu trùng DSL D67 từ bộ đệm; `tests/test_nl2dsl_vi.py`).
- **Ontology** (cấu hình phụ F-vi+ont): (h1) khối "Argument types" trong prompt, mỗi quan hệ một dòng lấy từ miền dự định của `configs/data/finreflectkg_sub_ontology.yaml` (`src/finhrm/queries/ontology_types.py`, chỉ đọc); (h2) phép kiểm kiểu (e) sau phép kiểm chiều D67, cùng cách lan truyền; báo nhầm trên mọi truy vấn train lúc đầu 0,091 (`3p`) → theo quy tắc bỏ (e) cho `involved_in`, `produces`, còn ≤ 0,032 (`type_check_train_false_alarms.md`).
- **Dữ liệu:** dev = 270 câu (a) + 54 câu (c) do Claude dịch (`dev_vi.csv`; lạc quan); tập kiểm tra 121 câu người dùng viết (40 dịch từ tập kiểm tra D70 để so cặp Việt–Anh, 81 viết mới trên truy vấn valid chưa dùng, seed 20261113; `human_test/questions_to_write.csv`); tập câu mẫu 900 câu (100 mỗi loại, seed 20261114) sinh bằng `nl_templates_vi.py` (tên thực thể giữ tiếng Anh) và `nl_templates.py`, cho so cặp đủ cỡ mẫu. Dựng: `scripts/finlogicqa_vi_build.py {test,dev,templates,user}`.
- **Demo:** tự nhận ngôn ngữ + công tắc (`docs/demo.md`).

### 13.2. Dev (lạc quan; 4 cấu hình, mỗi cấu hình một lần; `dev/dev_summary.md`, `dev_log.md`)

| cấu hình | hợp lệ | khớp chính xác (a + c) | (a) | (c) | nối thực thể |
|---|---|---|---|---|---|
| **F-vi** | 0,923 | 0,636 | 0,678 | 0,426 | 0,972 |
| +h1 (kiểu trong prompt) | 0,932 | 0,636 | 0,670 | 0,463 | 0,969 |
| +h2 (kiểm kiểu) | 0,923 | 0,633 | 0,674 | 0,426 | 0,972 |
| +h1+h2 (F-vi+ont) | 0,932 | 0,630 | 0,667 | 0,444 | 0,969 |
| tiếng Anh D67, cùng 324 truy vấn (tham chiếu) | 0,969 | 0,694 | 0,737 | 0,481 | 0,986 |

Macro 9 loại. Quy tắc D75 (8): F-vi+ont − F-vi = −0,006 (cần ≥ +0,03) → **main = F-vi**. Ngưỡng bảng bí danh (2) không chạm: nối thực thể 0,972, điểm neo Qwen còn chữ Việt 0,005 (chỉ "Estée Lauder"). Phép kiểm kiểu chỉ bắt 9–15 lần trên 324 câu; lỗi bị bắt nhiều nhất là "không phải cây" (71–74 lần). Đọc: trên câu dịch sát, tiếng Việt thấp hơn tiếng Anh khoảng 0,06 điểm khớp, nối thực thể gần như không giảm; ontology trong prompt không đổi gì đo được trên dev (dev nhỏ và lạc quan, xem D75 (11)).

### 13.3. Tập kiểm tra 121 câu người dùng viết và 900 câu mẫu, chạy một lần (2026-11-07; `test/compare_test.md`, `compare_tpl.md`, `report_parts.md`, `f1_test.md`, `timing.md`)

Một lượt `bash scripts/d75_test.sh llm` rồi `docker` (sai sót quy trình ở cuối log `llm` ghi dưới D75: `exit 2` do Claude sửa script đang chạy, sau khi mọi lệnh đã xong; không chạy lại). Tập: 40 câu (e1, người dùng dịch từ tập kiểm tra D70, 5 loại `2p 3p ip pi up`) + 81 câu (e2, người dùng viết mới, 9 loại); 16 câu có tên thực thể tiếng Việt. Khớp chính xác và hợp lệ là trung bình theo loại.

| dòng | hợp lệ | khớp chính xác (121) | e1 (40) | e2 (81) | nối thực thể | giây/câu |
|---|---|---|---|---|---|---|
| **main** (F-vi, D67) | 0,954 | **0,601** | 0,400 | 0,630 | 0,969 | 1,0 |
| ont (F-vi + h1 + h2) | 0,943 | 0,571 | 0,400 | 0,617 | 0,967 | 1,1 |
| main không vòng kiểm tra | 0,805 | 0,478 | 0,275 | 0,481 | 0,960 | 0,7 |
| main + suy nghĩ (mainT) | 0,980 | **0,754** | 0,575 | 0,778 | 0,974 | 16,5 |
| main trên câu bỏ dấu | 0,892 | 0,360 | 0,200 | 0,395 | 0,928 | 1,3 |
| oracle DSL | 1,000 | 0,987 | 0,975 | 0,988 | 0,990 | – |
| tiếng Anh D70 dòng F (cùng 40 truy vấn e1) | 0,950 | – | 0,425 | – | – | – |

So cặp (bootstrap phân tầng theo loại, 10.000 lần, seed 20261103; câu bất đồng = chỉ A đúng / chỉ B đúng):

| chênh | n | khớp chính xác A − B [KTC 95%] | câu bất đồng | đọc |
|---|---|---|---|---|
| ont − main | 121 | −0,030 [−0,086; +0,020] | 4 / 5 | không đủ cỡ mẫu để kết luận |
| ont − main (e1 / e2) | 40 / 81 | +0,000 / −0,012 | 1 / 1, 3 / 4 | không đủ cỡ mẫu để kết luận |
| main − tiếng Anh (e1) | 40 | −0,025 [−0,125; +0,075] | 2 / 3 | không đủ cỡ mẫu để kết luận |
| mainT − main | 121 | **+0,153 [+0,089; +0,219]** | 22 / 3 | A cao hơn |
| main bỏ dấu − main | 121 | **−0,240 [−0,324; −0,158]** | 4 / 31 | A thấp hơn |
| main − không vòng kiểm tra | 121 | **+0,123 [+0,072; +0,179]** | 17 / 0 | A cao hơn |
| tpl ont − tpl F-vi (900 câu mẫu) | 900 | −0,009 [−0,028; +0,010] | 35 / 43 | không đủ cỡ mẫu để kết luận |
| tpl F-vi − tpl tiếng Anh (900 câu mẫu) | 900 | **−0,089 [−0,117; −0,061]** | 45 / 125 | A thấp hơn |

- **Câu mẫu 900:** khớp chính xác F-vi 0,673, F-vi+ont 0,664, tiếng Anh D67 0,762; hợp lệ 0,920 / 0,899 / 0,970 (ont − F-vi hợp lệ −0,021 [−0,038; −0,006]: ont sinh nhiều DSL "không phải cây" hơn, 88 so với 67); nối thực thể 0,991 / 0,992 / 0,994. Khoảng cách Việt–Anh nằm ở cấu trúc (lỗi "không phải cây" 67 so với 25), không ở nối thực thể; số câu đảo chiều tiếng Việt còn ít hơn (60 so với 89; −0,032 [−0,048; −0,017]).
- **Nối thực thể:** chung 0,969 (trên 71 câu đúng cấu trúc); 16 câu tên tiếng Việt 0,870 (13 câu đúng cấu trúc; chỉ mô tả); điểm neo của main còn chữ Việt 0,005 (một lần "Trung Quốc"); mainT 0,000.
- **Theo loại, main (chỉ mô tả, 9–17 câu mỗi loại):** `3p` 0,235 thấp nhất, `pi` 0,412, `up` 0,412, `1p` 0,444; `2u` 1,000, `2i` 0,889. Lỗi vòng kiểm tra không sửa được: "không phải cây" 6, ngữ nghĩa 1.
- **Hệ thống (F1 D66, `f1_test.md`; k = 10 là our method, theo ghi chú áp dụng D72 báo kèm k = 0 và hằng số theo loại):**

| dòng | F1 (k = 10) | recall khó (k = 10) | F1 k = 0 | F1 hằng số theo loại | recall khó hằng số |
|---|---|---|---|---|---|
| oracle | 0,617 | 0,254 | 0,794 | 0,800 | 0,056 |
| **main** | **0,449** | 0,236 | 0,534 | 0,541 | 0,070 |
| ont | 0,451 | 0,209 | 0,535 | 0,535 | 0,048 |
| mainT | 0,527 | 0,256 | 0,649 | 0,655 | 0,070 |

  main có 7/121 DSL không biên dịch trên KG (không tập đáp án), ont 7, mainT 3. Tham chiếu tiếng Anh D70 (40 câu): F 0,410, oracle 0,654.
- **Thời gian** (`timing.md`, RTX 4060 laptop): main 1,08 s/câu tổng (LLM lượt đầu 0,71, sinh lại 0,33, 29% câu có sinh lại; tầng 1 ~1 ms; tầng 2 0,04 s), ngang tiếng Anh (0,9–1,1 s); mainT 16,5 s/câu chỉ phần LLM (e1 21,2, e2 14,1).
- **Kỳ vọng D75 (12) của Claude** (người dùng: không có): F-vi e1 0,25–0,40: **đạt** (0,400, ở biên trên); F-vi − F-en trên e1 âm, KTC có thể chứa 0: **đạt** (−0,025); nối thực thể 0,85–0,95: **sai** (0,969, cao hơn); giảm do cả nối lẫn cấu trúc/chiều quan hệ: **sai** (chủ yếu cấu trúc; nối gần như không giảm, đảo chiều ít hơn); điểm neo chữ Việt ≤ 5%: **đạt** (0,5%); 900 câu mẫu F-vi − F-en từ −0,02 đến −0,10: **đạt** (−0,089); ontology trên 121 câu 0,00 đến +0,08: **sai** (−0,030; KTC chứa 0 như dự đoán); trên 900 câu mẫu +0,01 đến +0,05: **sai** (−0,009); lợi chủ yếu do giảm đảo chiều: **sai** (57 so với 60, không đổi); báo nhầm (e) cao hơn D67, phải bỏ (e) ở 1–3 quan hệ: **đạt** (bỏ 2, trước dev); main = F-vi+ont với xác suất ~40%: không xảy ra (main = F-vi); main+T − main +0,10 đến +0,30, 15–25 s/câu: **đạt** (+0,153; 16,5 s); main không dấu − main −0,05 đến −0,25: **đạt** (−0,240, gần biên).
- **Đọc đúng mức:** (i) **Việt–Anh:** trên 40 câu người viết không thấy chênh (−0,025, nhưng KTC rộng ±0,10, 5 câu bất đồng); trên 900 câu mẫu tiếng Việt thấp hơn khoảng 0,09 điểm khớp, gần hết do Qwen dựng sai cấu trúc truy vấn từ câu tiếng Việt, không do nối tên. (ii) **Ontology** (kiểu trong prompt + kiểm kiểu): không đo được tác dụng; trên 900 câu mẫu còn làm giảm nhẹ tỉ lệ hợp lệ; cỡ mẫu 900 đủ phát hiện chênh khoảng 0,03–0,05 (D75 (11)), nên nếu có lợi thì nhỏ hơn mức đó. (iii) **Suy nghĩ:** lợi chắc (+0,153, 22 câu sửa đúng / 3 câu làm hỏng), lặp lại kết quả tiếng Anh D70 (+0,225), đổi lấy 16 lần thời gian; là bằng chứng cho D71 (sau đó suy nghĩ được đưa vào our method, mục 15). (iv) **Vòng kiểm tra D67:** có lợi trên tiếng Việt (+0,123, không làm hỏng câu nào), khác tiếng Anh (khớp +0,070 nhưng MRR đầu-cuối không tăng). (v) **Câu bỏ dấu:** giảm mạnh (−0,24), nên giới hạn "gõ không dấu" ở demo là thật. (vi) e1 thấp hơn e2 vì e1 chỉ gồm 5 loại khó (`2p 3p ip pi up`), không so trực tiếp được.

### 13.4. Ba tình huống mẫu (D75 (14); `cases/run.{json,md}`, `scripts/d75_cases_run.py`, 2026-11-07; chỉ minh họa)

Truy vấn chọn theo quy tắc (`cases/chosen.json`, cả ba loại `pi`); câu tiếng Việt Claude viết, commit trước khi chạy (`cases/questions_claude.csv`, `b32013b`); chạy qua demo (main, vòng kiểm tra, tầng 1 + top-10 tầng 2 B2), cùng DSL chuẩn. Báo nguyên trạng; nhận xét dưới đây là của Claude; người dùng duyệt 2026-11-07 (phiên 19).

| tình huống | câu hỏi | DSL của Qwen = chuẩn? | tầng 1 | đáp án tầng 1 bậc cao nhất và dẫn xuất |
|---|---|---|---|---|
| 1 rủi ro nguồn cung | Cigna phụ thuộc vào những đơn vị nào mà cũng được một doanh nghiệp hoạt động tại Canada cung cấp? | có (một lượt) | 6 | U.S. Government: Boeing `operates_in` Canada, Boeing `supplies` U.S. Government, Cigna `depends_on` U.S. Government |
| 2 quản lý nhà nước | Consolidated Edison chịu sự điều chỉnh của những cơ quan nào mà các doanh nghiệp hoạt động trong ngành tiện ích (Utility) cũng chịu sự điều chỉnh? | có (sau một lần sinh lại của vòng kiểm tra) | 13 | SEC: Consolidated Edison `operates_in` Utility, Consolidated Edison `subject_to` SEC (hai lần) |
| 3 sở hữu | Walt Disney hợp tác với những đơn vị nào mà một doanh nghiệp hoạt động tại Maryland có nắm cổ phần? | có (một lượt; "Walt Disney" nối vào `co:dis`) | 4 | Apple Inc.: Target `operates_in` Maryland, Target `has_stake_in` Apple, Disney `partners_with` Apple |

- **Tầng 1 và tầng 2 giống hệt giữa DSL của Qwen và DSL chuẩn** ở cả ba (DSL trùng dạng chính tắc). Thời gian LLM 1,0–2,1 s/câu; tầng 2 dưới 0,1 s (lần gọi đầu 1,0 s gồm khởi động).
- **Chất lượng nút:** tình huống 1, tầng 1 gồm cả nút không phải tổ chức ("general partner", "prescription drug", "provider network"), tầng 2 có "software update"; tình huống 3, tầng 2 có "legal department", "downreits". Đây là độ phân giải thực thể của FinReflectKG-sub v1 (đuôi `depends_on`, `partners_with` là khái niệm chung), không phải lỗi bộ phân tích.
- **Dẫn xuất tầm thường:** tình huống 2, biến ∃X nhận chính Consolidated Edison (công ty hoạt động trong ngành Utility), nên mọi cơ quan quản lý Con Edison đều thỏa; câu hỏi "các doanh nghiệp khác" không viết được bằng DSL hiện tại (không có ràng buộc X ≠ điểm neo).
- **Chứng cứ 10-K (đoạn `chunk_text` của cạnh):** tình huống 3, cạnh `has_stake_in(Target, Apple)` lấy từ câu "We have consumer-facing relationships with a variety of other companies, including Apple, CVS, Disney, …" trong 10-K 2023 của Target, tức **quan hệ kinh doanh, không phải nắm cổ phần**: cạnh trích xuất sai, nên đáp án "Apple" của tầng 1 đúng theo KG nhưng sai theo thực tế (khớp mức tuân thủ miền giá trị `has_stake_in` 0,69 ở `docs/ontology.md` và độ chính xác thấp của tầng công ty–công ty ở D22). Tình huống 1, `supplies(Boeing, U.S. Government)` dẫn về bảng doanh thu theo khách hàng Government (hợp lý); `depends_on(Cigna, U.S. Government)` dẫn về đoạn rủi ro quy định. Tình huống 2, `operates_in(Con Edison, Utility)` dẫn về một đoạn về văn hóa an toàn, 400 ký tự đầu không nêu "utility". Ba ví dụ cho thấy vết suy luận kèm đoạn nguồn giúp người đọc phát hiện cạnh sai, đúng mục đích của tầng 1 "khớp trên KG hiện có".

## 14. Hits@k của hệ thống và mốc LLM (D76; `results/finlogicqa/d76/`, `scripts/d76_rank_metrics.py`, 2026-11-07)

Số bổ sung đặt cạnh F1 D66, giúp đọc theo định dạng KGQA/CQA; không thay F1, không dùng để chọn cấu hình. Ghi trước `6ae5c35`, mã `622f61c`, một lượt (85 giây GPU), không gọi lại LLM. Thứ hạng hệ thống: đáp án tầng 1 trước (theo điểm B2), rồi mọi thực thể còn lại theo điểm B2; ToG và đóng sách theo thứ tự LLM liệt kê, thực thể không liệt kê không trúng. **KGQA** H@k: có ít nhất một đáp án dễ ∪ khó trong k vị trí đầu (không lọc; định dạng ToG/WebQSP). **CQA**: hạng lọc của đáp án khó (định dạng FB15k-237). Macro theo loại.

**Kiểm hồi quy:** tầng 1 và top-10 tầng 2 tính lại trùng `system_sets*.jsonl` ở mọi câu của mọi dòng; MRR chỉ B2 trùng `e2e_B2*.json` tới 4 chữ số ở mọi dòng có tệp đối chiếu.

| tập | dòng | F1 (D66) | KGQA H@1 | KGQA H@10 | CQA MRR | CQA H@10 |
|---|---|---|---|---|---|---|
| (a) 270 câu mẫu | our method | 0,495 | **0,752** | 0,833 | 0,140 | 0,246 |
| | oracle DSL | 0,615 | 0,911 | 0,967 | 0,156 | 0,289 |
| | Qwen ToG | 0,075 | 0,304 | 0,478 | 0,022 | 0,030 |
| | Qwen đóng sách | 0,038 | 0,111 | 0,263 | 0,021 | 0,037 |
| 120 câu phủ định | our method | 0,544 | **0,808** | 0,900 | 0,064 | 0,128 |
| | oracle DSL | 0,647 | 0,975 | 0,983 | 0,066 | 0,133 |
| | Qwen ToG | 0,068 | 0,317 | 0,492 | 0,017 | 0,017 |
| (c) 54 câu người dùng | our method | 0,377 | **0,611** | 0,722 | 0,127 | 0,185 |
| | oracle DSL | 0,645 | 0,944 | 0,981 | 0,212 | 0,302 |
| | Qwen ToG | 0,086 | 0,370 | 0,537 | 0,019 | 0,019 |
| 40 câu kiểm tra EN (D70) | F (our method) | 0,410 | **0,650** | 0,750 | 0,060 | 0,099 |
| | F+T (suy nghĩ) | | 0,725 | 0,800 | 0,082 | 0,166 |
| | oracle DSL | 0,654 | 0,950 | 0,975 | 0,109 | 0,176 |
| 121 câu kiểm tra tiếng Việt | main (our method) | 0,449 | **0,686** | 0,826 | 0,107 | 0,224 |
| | mainT (suy nghĩ) | 0,527 | 0,807 | 0,890 | 0,125 | 0,259 |
| | oracle DSL | 0,617 | 0,943 | 0,975 | 0,139 | 0,255 |

So cặp our method − Qwen ToG (bootstrap ghép cặp phân tầng, 10.000 lần, seed 20261103, 95%):

| tập | KGQA H@1 | CQA MRR |
|---|---|---|
| (a) 270 | +0,448 [+0,385; +0,507] | +0,119 [+0,093; +0,144] |
| 120 phủ định | +0,492 [+0,400; +0,575] | +0,048 [+0,016; +0,081] |
| (c) 54 | +0,241 [+0,111; +0,370] | +0,108 [+0,042; +0,172] |

Bảng đủ (H@3, CQA H@1/H@3, no checker, ont, R, theo loại) ở `results/finlogicqa/d76/report.md`. Dòng F+T trên 40 câu chỉ có Hits@k ở đây; F1 D66 của nó tính ở D71 (0,478, mục 15.2).

**Kỳ vọng D76 (8) của Claude:** (e1) H@1 KGQA our method (a) trong [0,55; 0,80] và cao hơn F1: **đạt** (0,752). (e2) H@10 ≥ 0,80: **đạt** (0,833). (e3) ToG ≤ 0,25 và đóng sách ≤ 0,10: **sai** (0,304; 0,111). (e4) cận dưới KTC H@1 > 0 trên cả ba tập: **đạt**. (e5) MRR CQA theo thứ hạng hệ thống ≤ chỉ B2, chênh ≤ 0,03: độ lớn **đạt** (|chênh| ≤ 0,006 ở mọi dòng), chiều **sai** ở 120 câu phủ định (+0,0009 mọi dòng), oracle và F+T trên 40 câu (+0,0025; +0,0061): tầng 1 có khi đưa đáp án khó lên trước (bao đóng luật (a) chứa cạnh trùng valid). (e6) tiếng Việt main thấp hơn (a) nhưng cao hơn F1 0,449 của nó: **đạt** (0,686).

**Đọc kết quả (của Claude; người dùng duyệt 2026-11-07, phiên 19):**
- **Theo định dạng KGQA, hệ thống trả lời đúng ở đáp án đầu tiên 61–81% câu**, oracle DSL 91–98%. Khoảng cách F1 0,4–0,5 so với H@1 0,6–0,8 là do F1 đòi đủ cả tập (có câu tới 50 đáp án) và bị phạt bởi 10 dự đoán tầng 2; H@1 chỉ cần một đáp án đúng ở đầu. Chênh oracle − our method (0,16 trên (a), 0,33 trên (c)) là lỗi của bộ phân tích câu hỏi, cùng chiều với khớp chính xác.
- **Cách đọc đúng của H@1 cao:** đáp án dễ nằm sẵn trên đồ thị train, tầng 1 thực thi chính xác nên gần như chắc trúng khi DSL đúng (`1p` 1,000). H@1 KGQA chủ yếu đo bộ phân tích câu hỏi + thực thi, không đo suy luận đáp án thiếu. Phần dự đoán đáp án thiếu là CQA MRR 0,06–0,14 (H@10 0,10–0,25), thấp như cổng D23 đã cho thấy (B2 chỉ nhỉnh hơn mốc tra cứu + phổ biến); tầng 1 đứng trước không làm số này thay đổi đáng kể (|chênh| ≤ 0,006).
- **So với ToG**, khoảng cách hẹp hơn F1 nhưng vẫn lớn và chắc ở mọi tập: ToG tìm được một đáp án đúng ở đầu ở 30–37% câu (mạnh ở `2u`, `1p`), nhưng gần như không bao giờ ra đáp án khó (CQA MRR ≤ 0,022). Trên (c), chênh H@1 nhỏ nhất (+0,24) vì our method yếu ở `3p`, `ip`, `pi` câu người viết.
- **Không so số tuyệt đối với bài báo ngoài** (ToG với GPT-4 trên WebQSP khoảng 0,8 H@1): khác KG (Freebase sạch so với trích từ 10-K), khác câu hỏi (1–2 bước so với giao/hợp/phủ định 1–3 bước), khác mô hình. H@1 0,75 của hệ thống với Qwen3-8B chỉ có nghĩa khi so trên cùng tập.
- **Chế độ suy nghĩ** (bằng chứng cho D71; sau đó đưa vào our method, mục 15): tiếng Việt H@1 0,686 → 0,807, tiếng Anh D70 0,650 → 0,725; cùng chiều với khớp chính xác.

## 15. Chế độ suy nghĩ vào our method (D71; `results/finlogicqa/d71/`, 2026-11-07)

Our method = vòng kiểm tra D67 + suy nghĩ Qwen3 đúng thiết lập D70 (6) (T 0,6, top-p 0,95, top-k 20, seed 0, trần 2.048 token suy nghĩ, trả lời tham lam 256 token). Chế độ nhanh = D67 (tiếng Anh) / F-vi (tiếng Việt), lượt đã có, là ablation. Dev, mỗi lượt một lần; (c) EN dùng lại lượt D70 (6) qua bộ đệm (khớp 54/54). Trên 40 câu kiểm tra D70 chỉ tính lại F1 D66 từ DSL đã lưu (không gọi LLM, không chọn gì). Tầng 2 = B2 top-10 (D72: k = 10, kèm dòng k = 0 và hằng số theo loại). Bootstrap ghép cặp phân tầng theo loại, 10.000 lần, seed 20261103. Báo cáo đầy đủ: `results/finlogicqa/d71/report.md`.

### 15.1. Bộ phân tích câu hỏi

| tập | khớp chính xác nhanh | suy nghĩ | suy nghĩ − nhanh [KTC 95%] | nối thực thể nhanh / suy nghĩ | giây/câu nhanh / suy nghĩ | chạm trần |
|---|---|---|---|---|---|---|
| (a) 270 EN | 0,737 | 0,874 | +0,137 [+0,093; +0,181] | 0,987 / 0,988 | 0,8 / 12,5 | 4/288 |
| phủ định 120 EN | 0,800 | 0,875 | +0,075 [+0,000; +0,150] | 1,000 / 1,000 | 0,9 / 13,3 | 6/123 |
| (c) 54 EN | 0,481 | 0,685 | +0,204 [+0,111; +0,296] | 0,979 / 0,932 | 1,0 / 16,6 | 2/66 |
| (a) 270 VI dev | 0,678 | 0,733 | +0,056 [+0,000; +0,107] | 0,971 / 0,955 | 0,9 / 18,3 | 27/315 |
| (c) 54 VI dev | 0,426 | 0,611 | +0,185 [+0,074; +0,296] | 0,976 / 0,952 | 1,5 / 17,3 | 4/69 |

Hợp lệ khi suy nghĩ 0,978–1,000. Phủ định: không câu nào bỏ ¬ ở cả hai chế độ.

### 15.2. Hệ thống (F1 D66 và Hits@k D76)

| tập | F1 nhanh | F1 suy nghĩ | FT − F [KTC 95%] | recall khó nhanh / suy nghĩ | KGQA H@1 nhanh / suy nghĩ | oracle F1 |
|---|---|---|---|---|---|---|
| (a) 270 EN | 0,495 | 0,576 | +0,082 [+0,052; +0,112] | 0,250 / 0,267 | 0,752 / 0,859 | 0,615 |
| phủ định 120 EN | 0,544 | 0,589 | +0,045 [+0,004; +0,088] | 0,141 / 0,130 | 0,808 / 0,883 | 0,647 |
| (c) 54 EN | 0,377 | 0,499 | +0,122 [+0,056; +0,186] | 0,188 / 0,265 | 0,611 / 0,815 | 0,645 |
| 40 câu kiểm tra D70 | 0,410 | 0,478 | +0,069 [−0,017; +0,154] | 0,099 / 0,159 | — | 0,654 |

Dòng k = 0 (chỉ tầng 1): F1 suy nghĩ (a) 0,723, phủ định 0,769, (c) 0,642, D70 0,588. Kiểm hồi quy: tập hệ thống của dòng nhanh trùng tập đã lưu ở D66/D68/D70 (lệch 0/270, 0/120, 0/54, 0/40); Hits@k lệch tầng 1 và top-10 bằng 0.

### 15.3. Nhận xét

- **Suy nghĩ có lợi ở mọi tập dev**, cận dưới KTC ≥ 0 ở cả năm tập bộ phân tích; F1 hệ thống tăng 0,045–0,122. Lợi dồn vào chuỗi: (a) `2p` 0,67 → 0,97, `3p` 0,40 → 0,70, `up` 0,40 → 0,70; (c) `3p` 0,00 → 0,83; phủ định `inp` 0,63 → 0,83, `pin` 0,67 → 0,83. Giao `2i`/`3i` vốn cao, gần như không đổi; `2in`/`3in` giảm một câu mỗi loại.
- **Tiếng Việt lợi ít hơn trên (a)**: +0,056, 36 câu chỉ suy nghĩ đúng so với 21 câu chỉ chế độ nhanh đúng; `pi` giảm 0,70 → 0,57. Suy nghĩ tiếng Việt chạm trần 2.048 token nhiều hơn (8,6% lần gọi so với 1,4% ở (a) EN). Theo D71 (vi) không chỉnh trần; điều này là giới hạn, ghi vào Chương 5.
- **Nối thực thể giảm nhẹ khi suy nghĩ** ở (c) EN (0,979 → 0,932) và tiếng Việt (≈ −0,02); chưa kiểm nguyên nhân từng câu.
- **Phủ định**: DSL đúng hơn nhưng CQA MRR 0,064 → 0,055 và recall khó −0,011; khoảng cách nhỏ, không kiểm riêng.
- **Chi phí**: 12,5–18,3 giây/câu so với 0,8–1,5 giây (15–20 lần). Chế độ nhanh giữ làm công tắc trong demo.
- **40 câu D70 là tập kiểm tra đã dùng**: dòng ở đây chỉ tính lại từ DSL của lượt D70 duy nhất, không dùng để chọn gì; số trên dữ liệu chưa thấy ở mục 17 (tập test D78).

## 16. Phản hồi thực thi cho bộ phân tích câu hỏi (D77; `results/finlogicqa/d77/`, 2026-11-07)

Nền = our method D71. Hai thành phần, mỗi thành phần một cấu hình, mỗi cấu hình chạy một lần trên năm tập dev; quy tắc nhận D77 (6): điểm dev (trung bình không trọng số khớp chính xác macro của (a) EN, (c) EN, (a) VI, (c) VI) tăng ≥ +0,03 và không tập con nào, kể cả phủ định, giảm quá 0,02.

- **Cổng theo loại (D77 (2))**: DSL chuẩn của 1.230 truy vấn valid mới (100 mỗi loại, `up` 30) cho tầng 1 rỗng với tỉ lệ 0,00–0,09 ở `1p 2p 3p 2u up 2in 3in inp pin` (bật), 0,40 / 0,42 ở `2i` / `3i`, 0,14 / 0,13 ở `ip` / `pi` (tắt). Với phép giao, "tầng 1 rỗng" thường là đúng (đáp án chỉ có ở valid), nên không phải tín hiệu lỗi.
- **E: sinh lại một lần khi tầng 1 rỗng** (thông báo cố định D77 (3)): kích hoạt 39/768 câu, đổi DSL 9, đúng thêm 9, không làm hỏng câu nào; điểm dev 0,726 → 0,735 (+0,009); (a) EN +0,015, (c) EN +0,019, (a) VI +0,004, (c) VI 0, phủ định +0,025. **Bỏ.**
- **S: 2 mẫu suy nghĩ thêm + bỏ phiếu đa số** khi vòng kiểm tra thất bại hoặc tầng 1 vẫn rỗng: kích hoạt 52/768, đổi DSL 5, đúng thêm 4, không hỏng; +0,002 (phủ định +0,017). **Bỏ.**
- **Kết luận:** our method giữ D71; đóng băng ở `92feb79`. Cả hai thành phần an toàn (không câu nào từ đúng thành sai) nhưng hiếm kích hoạt: với suy nghĩ, vòng kiểm tra D67 đã bắt phần lớn lỗi bộ kiểm thấy được, và tầng 1 rỗng chỉ còn ở khoảng 5% câu. Giả thuyết (chưa kiểm từng câu): lỗi còn lại phần lớn cho kết quả khác rỗng nên tín hiệu thực thi không thấy. Đây là kết quả âm, báo trong Chương 5.

## 17. Tập test cuối FinLogicQA (D78, D79; `results/finlogicqa/d78/`, 2026-11-07)

Tập test duy nhất của bài: 104 truy vấn valid mới (13 loại × 8, không `pni`), câu EN và VI do người dùng viết (người dùng thực hiện, có sự hỗ trợ của Claude ở bước kiểm nghĩa; `meaning_check.md`), đóng băng `1128f4c` trước mọi lượt chạy; tỉ lệ bỏ 0/104. Một lượt chạy duy nhất (`scripts/d78_llm.sh`, `scripts/d78_docker.sh`, `scripts/d78_report.py`; `report.md`). Our method = D71 (đóng băng `92feb79`), KB-BINDER(6)-R = D79 (đóng băng `2963475`). Macro theo loại; 9 = loại không phủ định, 4 = phủ định.

**17.1. Khớp chính xác DSL**

| dòng | hợp lệ | khớp (13) | khớp (9) | khớp (4) | nối thực thể |
|---|---|---|---|---|---|
| EN our method | 0,990 | **0,654** | 0,653 | 0,656 | 0,971 |
| EN chế độ nhanh | 0,962 | 0,519 | 0,486 | 0,594 | 0,981 |
| EN không vòng kiểm tra | 0,923 | 0,635 | 0,625 | 0,656 | 0,970 |
| EN KB-BINDER(6)-R | 0,750 | 0,567 | 0,500 | 0,719 | 0,983 |
| EN DSL chuẩn | 1,000 | 0,990 | 0,986 | 1,000 | 0,995 |
| VI our method | 0,981 | **0,606** | 0,597 | 0,625 | 0,942 |
| VI chế độ nhanh | 0,923 | 0,529 | 0,556 | 0,469 | 0,947 |
| VI không vòng kiểm tra | 0,885 | 0,577 | 0,556 | 0,625 | 0,938 |

DSL chuẩn khớp 103/104: tên "Republic Of Kazakhstan" (t081) nối sang thực thể khác (trần bộ nối). Dòng "không vòng kiểm tra" là lần thử đầu của our method (cùng yêu cầu, trúng bộ đệm 104/104).

**17.2. Tập đáp án (F1 D66) và Hits@k (D76), EN**

| dòng | F1 (13) | F1 (9) | F1 (4) | recall khó | không đáp án | KGQA H@1 | CQA MRR | lần gọi / câu | giây / câu |
|---|---|---|---|---|---|---|---|---|---|
| our method (tầng 1 ∪ top-10 tầng 2) | 0,510 | 0,493 | 0,548 | 0,182 | 1 | 0,798 | 0,105 | 1,1 | 16,1 |
| our method chỉ tầng 1 | 0,623 | 0,595 | 0,686 | 0,000 | 23 | – | – | 1,1 | 16,1 |
| chế độ nhanh | 0,419 | 0,400 | 0,462 | 0,190 | 4 | 0,673 | 0,118 | 1,3 | 1,0 |
| không vòng kiểm tra | 0,475 | 0,455 | 0,519 | 0,192 | 8 | 0,750 | 0,113 | 1,0 | 13,5 |
| KB-BINDER(6)-R (tầng 1) | 0,550 | 0,491 | 0,681 | 0,010 | 26 | 0,644 | 0,000 | 6,0 | 5,7 |
| Qwen ToG | 0,073 | 0,082 | 0,053 | 0,023 | 14 | 0,288 | 0,007 | 21,7 | 18,8 |
| DSL chuẩn | 0,614 | 0,593 | 0,662 | 0,202 | 0 | 0,933 | 0,124 | 0 | 0 |

VI: our method F1 0,510, H@1 0,798; chế độ nhanh 0,427 / 0,654; không vòng kiểm tra 0,471 / 0,712.

**17.3. So cặp ghi trước** (bootstrap ghép cặp phân tầng theo loại, 10.000 lần, seed 20261103, 95%)

| so sánh | ước lượng | KTC 95% |
|---|---|---|
| (P1) our method − ToG, F1 | +0,437 | [+0,380; +0,493] |
| (P2) our method − chế độ nhanh, khớp chính xác | +0,135 | [+0,048; +0,221] |
| (P3) our method − KB-BINDER, F1 | −0,040 | [−0,108; +0,027] (không đủ cỡ mẫu để kết luận) |
| our method − không vòng kiểm tra, khớp | +0,019 | [−0,019; +0,058] (không đủ cỡ mẫu) |
| VI − EN của our method, khớp (cùng truy vấn) | −0,048 | [−0,125; +0,019] (không đủ cỡ mẫu) |
| our method chỉ tầng 1 − KB-BINDER, F1 | +0,073 | [+0,007; +0,143] |
| our method − KB-BINDER, khớp | +0,087 | [−0,019; +0,192] (không đủ cỡ mẫu) |
| KB-BINDER − ToG, F1 | +0,477 | [+0,405; +0,547] |
| our method − ToG, KGQA H@1 | +0,510 | [+0,423; +0,596] |
| our method − KB-BINDER, KGQA H@1 | +0,154 | [+0,077; +0,231] |

Đọc: our method hơn ToG rất rõ; suy nghĩ (D71) có lợi chắc trên dữ liệu chưa thấy (P2); vòng kiểm tra không còn lợi đo được khi đã bật suy nghĩ. Với KB-BINDER, F1 của our method thấp hơn một chút nhưng không có ý nghĩa thống kê, vì our method gộp top-10 tầng 2 (đổi độ chính xác lấy recall khó 0,182 so với 0,010); so trên cùng tầng 1, our method hơn (+0,073). KB-BINDER trả rỗng ở 26/104 câu (không ứng viên nào có đáp án), nên H@1 kém hơn 0,154.

**17.4. Nhãn phụ (mô tả)**: (6a) chỉ 1 truy vấn có quan hệ chưa có trong kho. (6b) truy vấn có khung (loại + quan hệ có chiều) trong kho D70: our method khớp 0,920 (n = 25), không có: 0,511 (n = 47); KB-BINDER 0,640 / 0,426. `written_first` (không ghi trước): EN 52 câu, our method EN 0,654 / VI 0,558; VI 52 câu, EN 0,654 / VI 0,654.

**17.5. Phân tích lỗi (chỉ đọc; `scripts/d78_errors.py`, `errors.md`)**

| dòng | sai | không hợp lệ | thực thể | đảo chiều | phủ định | cấu trúc | quan hệ |
|---|---|---|---|---|---|---|---|
| EN our method | 36 | 1 | 4 | 10 | 1 | 4 | 16 |
| VI our method | 41 | 2 | 8 | 7 | 2 | 7 | 15 |
| EN KB-BINDER | 45 | 26 | 2 | 4 | 1 | 3 | 9 |

Phát hiện chính (phân tích sau, không ghi trước, không đổi số nào; `scripts/d78_converse.py`, `converse.json`): **18/36 lỗi của our method EN trùng DSL chuẩn khi gộp cặp quan hệ nghịch đảo của KG** (`impacts(a, b)` = `impacted_by(b, a)`, `regulates(a, b)` = `subject_to(b, a)`) **và bỏ chiều của `competes_with`, `partners_with`**; khớp vi mô khi đó 0,654 → 0,827 (VI 12/41, 0,606 → 0,721; chế độ nhanh 13/50; KB-BINDER 4/45, 0,567 → 0,606). Các lỗi này đúng nghĩa câu hỏi, nhưng KG lưu hai quan hệ nghịch đảo thành hai tập cạnh khác nhau (do trích từ 10-K), nên tập đáp án khác. Ví dụ:
- t040 `2i` "What macro events or external risks impact both Ameren and Ecolab?": chuẩn `impacted_by("Ameren", Y) ∧ impacted_by("Ecolab", Y)`, dự đoán `impacts(Y, "Ameren") ∧ impacts(Y, "Ecolab")` (nghịch đảo).
- t060 `ip` "…partners of Expedia Group that are overseen by the Federal Reserve…": chuẩn `regulates("Federal Reserve", X)`, dự đoán `subject_to(X, "Federal Reserve")` (nghịch đảo).
- t085 `2u` "…partner with Union Pacific…": chuẩn `partners_with("Union Pacific Corporation", Y)`, dự đoán `partners_with(Y, "Union Pacific")` (đối xứng).
- t059 `ip` "What supplies are needed by businesses…": chuẩn `depends_on(X, Y)`, dự đoán `supplies(X, Y)` (quan hệ sai thật: từ "supplies" trong câu kéo về `supplies`).
- t069 `pi` "…operating region for businesses in Banking?": dự đoán `operates_in("Norfolk Southern", Y) ∧ member_of(Y, "Banking")` (cấu trúc: bỏ biến trung gian).
- t122 `inp` "…excluding those that EQT Corporation depends on?": dự đoán đặt ¬ trên Y thay vì X (vị trí ¬).
- t068 `pi`: dự đoán lặp `¬operates_in(…)` đến hết 256 token (không hợp lệ).
- t117 `3in`: tên "Moody’ S" (lỗi OCR trong KG) được viết lại thành "Moody's" và nối sang thực thể khác (thực thể).

KB-BINDER: lỗi chính là không có ứng viên nào cho đáp án (26/104, nhiều nhất ở `pi` 7, `3p` 5); nháp phân tích được 617/624 (0,989). Phủ định của KB-BINDER (khớp 0,719) cao hơn our method (0,656); 40 ví dụ phủ định trong kho của KB-BINDER do Claude viết sau khi đã đọc câu test (D79 ghi chú (9), rủi ro rò rỉ đã thừa nhận trước), nên số này có thể lạc quan.

**17.6. So với kỳ vọng ghi trước** (D78 (8), D79 (8)): trong khoảng: tỉ lệ bỏ, khớp EN 13 loại (0,654, kỳ vọng 0,50–0,70) và 9 loại, VI (0,606), VI − EN chứa 0, chế độ nhanh − our method (−0,135, KTC không chứa 0), không vòng kiểm tra chứa 0, F1 our method / oracle / ToG, (P1), (6a), (6b). Ngoài kỳ vọng: phủ định 0,656 (hơi trên 0,35–0,65; giảm 0,22 so với dev như dự đoán); H@1 0,798 (kỳ vọng 0,65); KB-BINDER mạnh hơn nhiều (khớp 0,567 so với 0,40; F1 0,550 so với 0,40; KB-BINDER − ToG +0,477 so với +0,30), không ứng viên 25% (kỳ vọng 5–15%), nháp phân tích được 0,989 (kỳ vọng 0,85–0,95), 5,7 giây/câu (kỳ vọng 10–25); (P3) −0,040 (kỳ vọng +0,05, cùng chứa 0); chỉ tầng 1 − KB-BINDER +0,073 (kỳ vọng +0,10–0,15).

Sự cố chấm (D78 (9)): `d78_report.py` lỗi `KeyError: 'anchors_gold'` ở dòng có DSL lỗi; sửa mã chấm (đếm 0) và tính lại từ dự đoán đã lưu, không chạy lại LLM hay Docker (`run_log.md`).

**17.7. Khớp chính xác sau khi gộp quan hệ nghịch đảo (D80; phân tích sau, không ghi trước, không thay số chính)**

Gộp `impacts(a, b)` = `impacted_by(b, a)`, `regulates(a, b)` = `subject_to(b, a)`, bỏ chiều `competes_with`, `partners_with` (`scripts/d78_converse.py`, `converse.json`). Macro theo loại (trùng vi mô vì mỗi loại 8 truy vấn). Chỉ áp cho khớp DSL; F1 và Hits@k vẫn theo cạnh của KG.

| dòng | khớp | khớp sau gộp | số câu sai được gộp |
|---|---|---|---|
| EN our method | 0,654 | 0,827 | 18/36 |
| EN chế độ nhanh | 0,519 | 0,644 | 13/50 |
| EN không vòng kiểm tra | 0,635 | 0,798 | 17/38 |
| EN KB-BINDER(6)-R | 0,567 | 0,606 | 4/45 |
| VI our method | 0,606 | 0,721 | 12/41 |
| VI chế độ nhanh | 0,529 | 0,644 | 12/49 |
| VI không vòng kiểm tra | 0,577 | 0,673 | 10/44 |

Đọc: khoảng một nửa lỗi của our method EN là chọn quan hệ nghịch đảo hoặc chiều ngược của quan hệ đối xứng, đúng nghĩa câu hỏi nhưng khác cạnh trong KG v1; đây là giới hạn của lược đồ KG (quan hệ nghịch đảo trích riêng từ 10-K), không sửa KG v1. Giả thuyết (chưa kiểm từng câu): KB-BINDER ít gặp loại lỗi này vì chép mẫu quan hệ của các ví dụ train gần nhất theo BM25.

## 18. Độ dao động theo seed của cấu hình chính trên tập test (D84, sửa đổi phiên 22: 3 lần; `results/finlogicqa/d84/`)

Ghi D84 trước khi chạy (`446cdca`), sửa thành 3 lần ở phiên 22 (`389c22f`). Seed 1 chạy 2026-11-08/09, seed 2 2026-11-09 (llama-server cùng cờ D78; `scripts/d84_llm.sh 1 2`, rồi `scripts/d84_docker.sh 1 2`, `scripts/d84_report.py`; kết quả `results/finlogicqa/d84/report.{json,md}`, `s1/`, `s2/`). Seed 0 là lượt D78 và vẫn là số chính (D84 (4)); seed 0 trong báo cáo trùng từng số của mục 17. Lượt seed 2 chạy qua hai commit (`702479f`, `eca2c76`); commit giữa lượt chỉ ghi quyết định, mã đo không đổi.

| dòng | seed 0 (số chính) | min–max (3 lần) | TB ± ĐLC | từng seed (0 / 1 / 2) |
|---|---|---|---|---|
| khớp chính xác, our method EN | 0,654 | 0,635–0,673 | 0,654 ± 0,019 | 0,654 / 0,635 / 0,673 |
| khớp chính xác, our method VI | 0,606 | 0,567–0,606 | 0,587 ± 0,019 | 0,606 / 0,587 / 0,567 |
| khớp chính xác, bỏ vòng kiểm tra EN | 0,635 | 0,615–0,673 | 0,641 ± 0,029 | 0,635 / 0,615 / 0,673 |
| khớp chính xác, bỏ vòng kiểm tra VI | 0,577 | 0,548–0,577 | 0,558 ± 0,017 | 0,577 / 0,548 / 0,548 |
| khớp chính xác, KB-BINDER EN | 0,567 | 0,558–0,567 | 0,564 ± 0,006 | 0,567 / 0,567 / 0,558 |
| F1, our method EN | 0,510 | 0,500–0,525 | 0,512 ± 0,012 | 0,510 / 0,500 / 0,525 |
| F1, our method chỉ tầng ký hiệu EN | 0,623 | 0,598–0,630 | 0,617 ± 0,017 | 0,623 / 0,598 / 0,630 |
| F1, our method VI | 0,510 | 0,483–0,510 | 0,494 ± 0,014 | 0,510 / 0,489 / 0,483 |
| F1, KB-BINDER EN | 0,550 | 0,541–0,550 | 0,547 ± 0,005 | 0,550 / 0,550 / 0,541 |
| độ phủ đáp án khó, our method EN | 0,182 | 0,182–0,211 | 0,197 ± 0,014 | 0,182 / 0,211 / 0,199 |
| Hits@1, our method EN | 0,798 | 0,779–0,817 | 0,798 ± 0,019 | 0,798 / 0,779 / 0,817 |
| Hits@1, our method VI | 0,798 | 0,740–0,798 | 0,763 ± 0,031 | 0,798 / 0,740 / 0,750 |
| Hits@1, KB-BINDER EN | 0,644 | 0,635–0,644 | 0,641 ± 0,006 | 0,644 / 0,644 / 0,635 |

Phép so theo từng seed (bootstrap như D78; quy tắc D84 (5) đã sửa: "ổn định theo seed" khi cả 3 lần cùng cách đọc):

| so sánh | seed 0 | ước lượng qua 3 lần | KTC 95% | ổn định theo seed |
|---|---|---|---|---|
| P1 FT − ToG (F1) | +0,437 | +0,427 … +0,452 | dương 3/3 | có |
| P2 FT − F (khớp chính xác) | +0,135 | +0,115 … +0,154 | dương 3/3 | có |
| P3 FT − KBB (F1) | −0,040 | −0,049 … −0,016 | chứa 0 3/3 | có |
| FT − T (khớp chính xác) | +0,019 | +0,000 … +0,019 | chứa 0 3/3 | có |
| KBB − ToG (F1) | +0,477 | +0,468 … +0,477 | dương 3/3 | có |
| FT − ToG (Hits@1) | +0,510 | +0,490 … +0,529 | dương 3/3 | có |
| FT − KBB (Hits@1) | +0,154 | +0,135 … +0,183 | dương 3/3 | có |
| viFT − FT (khớp chính xác, cùng truy vấn) | −0,048 | −0,106 … −0,048 | chứa 0 2/3, âm 1/3 | không (phụ thuộc lần lấy mẫu) |
| FT chỉ tầng ký hiệu − KBB (F1) | +0,073 | +0,049 … +0,089 | dương 2/3, chứa 0 1/3 | không (phụ thuộc lần lấy mẫu) |
| FT − KBB (khớp chính xác) | +0,087 | +0,067 … +0,115 | chứa 0 2/3, dương 1/3 | không (phụ thuộc lần lấy mẫu) |

**Đọc.** (1) Ba kết luận chính của D78 **ổn định theo seed**: our method hơn Think-on-Graph (P1) và hơn chế độ nhanh (P2) ở cả ba lần, khác KB-BINDER về F1 không đủ cỡ mẫu (P3) ở cả ba lần. Kỳ vọng D84 (6) đúng cả bốn điểm (ĐLC khớp chính xác EN 0,019 trong 0,01–0,03; P1 dương; P2 dương, ở cả ba lần chứ không chỉ phần lớn; P3 chứa 0). (2) Ba so sánh phụ **phụ thuộc lần lấy mẫu**: tiếng Việt so với tiếng Anh trên cùng truy vấn (seed 2: −0,106, khoảng tin cậy không chứa 0); our method chỉ tầng ký hiệu so với KB-BINDER về F1 (mục 17 và bản thảo 5.2.4 báo +0,073 có khoảng tin cậy dương; dương ở 2/3 lần); khớp chính xác so với KB-BINDER (dương ở 1/3 lần). Theo D84 (5), khóa luận ghi "phụ thuộc lần lấy mẫu" kèm số lần, không đổi số chính. (3) **Với câu tiếng Việt, seed 0 là lần cao nhất** ở khớp chính xác (0,606 so với 0,587, 0,567), F1 (0,510 so với 0,489, 0,483) và Hits@1 (0,798 so với 0,740, 0,750), nên số chính tiếng Việt cao hơn trung bình ba lần khoảng 0,02 khớp chính xác, 0,016 F1 và 0,035 Hits@1; tiếng Anh nằm giữa khoảng. (4) KB-BINDER gần như tất định: nhiệt độ 0,3, trung bình 1,13 / 1,12 / 1,09 bản nháp thô khác nhau trong sáu bản mỗi câu (seed 0 / 1 / 2); bỏ phiếu cho DSL cuối trùng seed 0 ở 104/104 câu (seed 1) và 103/104 (seed 2). (5) "Bỏ vòng kiểm tra" cùng lần sinh đầu với our method nên dao động cùng chiều; FT − T chứa 0 ở cả ba lần.

Bản thảo (V9-2): `docs/thesis_v9/spec/d84.json`, sinh bằng `scripts/thesis/d84_spec.py` từ `report.json`: gạch đầu dòng ở 5.6.3 (lấy mẫu, ba lần, ba so sánh phụ phụ thuộc lần lấy mẫu, seed 0 cao nhất ở tiếng Việt), một câu dưới Bảng 5.10 và 5.11, Bảng D.5.

## 19. Tầng ký hiệu trên đồ thị gộp quan hệ nghịch đảo và đối xứng (D85; `scripts/d85_merged_graph.py`, `results/finlogicqa/d85/`, 2026-11-08)

Phân tích phụ, ghi D85 trước khi viết mã; ý tưởng có sau khi thấy số test D78 và D80, nên không phải ghi trước ở cấp D78. Không đổi số chính, không gọi LLM, không chạy B2, không sửa KG v1 trên đĩa. Câu hỏi: trong khoảng cách F1 giữa our method và DSL chuẩn ở **tầng ký hiệu**, bao nhiêu phần do KG v1 lưu cặp quan hệ nghịch đảo và quan hệ đối xứng thành tập cạnh riêng?

**Cách làm.** Từ DSL đã lưu của lượt D78 (`pred_*.eval.jsonl`, đã nối thực thể), thực thi lại tầng 1 bằng `sampler.execute` trên ba đồ thị dựng trong bộ nhớ: **G** (gốc), **M1** (`regulates(a, b) ⇄ subject_to(b, a)` hai chiều; bao đóng đối xứng `competes_with`, `partners_with`: đúng các quan hệ có luật định nghĩa trong `rules.CANDIDATES`), **M2** (M1 + `impacts(a, b) ⇄ impacted_by(b, a)`; gộp theo nghĩa tiếng Anh của tên quan hệ, không phải tiên đề của đặc tả ontology, và trái với dữ liệu: `impacted_impacts` PCA 0,003, mục 3.2). Gộp áp riêng cho train và valid (chia theo cặp nút nên cạnh đảo của cạnh valid vẫn thuộc valid). Bao đóng (a) tính lại trên train gộp với ba luật D59. Đáp án chuẩn theo định nghĩa BetaE: dễ = thực thi DSL chuẩn trên train gộp, khó = thực thi trên train ∪ valid gộp trừ dễ. Kiểm hồi quy trên G (bắt buộc, assert trong mã): tầng 1 trùng `system_sets_*.jsonl` ở 104 × 8 dòng, đáp án chuẩn trùng `valid-{easy,hard}-answers.pkl`, bao đóng 1.003 cạnh. Dòng "oracle" ở đây là **DSL chuẩn chỉ tầng 1** (D78 không báo dòng này; 0,795 trên G), nên chỉ so với dòng "chỉ tầng ký hiệu" (0,623), không so với dòng hệ thống đủ hai tầng.

| biến thể | cạnh train | cạnh valid | bao đóng (a) | câu đổi đáp án chuẩn | cỡ đáp án chuẩn TB |
|---|---|---|---|---|---|
| G | 153.216 | 8.318 | 1.003 | 0 | 19,2 |
| M1 | 176.282 | 9.616 | 429 | 9 | 23,9 |
| M2 | 192.680 | 10.538 | 429 | 9 | 23,9 |

Bao đóng (a) nhỏ hơn trên M1/M2 vì `subject_to(c, x)` đã có sẵn cho mọi `regulates(x, c)` sau khi gộp, nên luật H1 không còn suy được cạnh mới. Chín truy vấn chuẩn đổi tập đáp án (đều do bao đóng đối xứng ở M1; M2 không đổi thêm câu nào).

| dòng (chỉ tầng ký hiệu) | F1 trên G | F1 trên M1 | F1 trên M2 | câu rỗng G / M1 / M2 |
|---|---|---|---|---|
| EN our method | 0,623 | 0,670 | 0,715 | 23 / 21 / 16 |
| EN chế độ nhanh | 0,474 | 0,488 | 0,515 | 34 / 33 / 29 |
| EN không vòng kiểm tra | 0,584 | 0,631 | 0,675 | 28 / 25 / 20 |
| EN KB-BINDER(6)-R | 0,550 | 0,566 | 0,566 | 26 / 26 / 26 |
| DSL chuẩn | 0,795 | 0,796 | 0,796 | 11 / 11 / 11 |
| VI our method | 0,612 | 0,643 | 0,662 | 25 / 23 / 20 |
| VI chế độ nhanh | 0,507 | 0,513 | 0,546 | 31 / 31 / 25 |
| VI không vòng kiểm tra | 0,580 | 0,611 | 0,630 | 31 / 29 / 26 |

| khoảng cách DSL chuẩn − our method (F1, chỉ tầng 1) | G | M1 | M2 | thu hẹp M1 | thu hẹp M2 |
|---|---|---|---|---|---|
| EN | 0,173 | 0,126 | 0,082 | 27% | 53% |
| VI | 0,184 | 0,153 | 0,134 | 17% | 27% |

**Đọc.** Recall khó bằng 0 ở mọi biến thể như dự đoán theo cấu trúc (D85 (2)). Trên M2, F1 chỉ tầng 1 của our method EN tăng 0,623 → 0,715, DSL chuẩn gần như không đổi (0,795 → 0,796), nên khoảng cách thu hẹp 53% (M1: 27%); tiếng Việt thu hẹp ít hơn (27%) vì lỗi VI nhiều hơn ở cấu trúc và thực thể (17.5). KB-BINDER chỉ tăng 0,016 (M1) và không đổi thêm ở M2, khớp với 4/45 câu gộp được của D80. Theo loại (`report.md`): tăng nhiều nhất ở `3p` (0,695 → 0,914), `pin` (0,656 → 0,798), `2in` (0,850 → 0,970), `inp`, `pi`, `2u`; **giảm nhẹ ở `ip` (0,341 → 0,324 trên M1) và `up`** vì tập đáp án chuẩn lớn lên theo bao đóng đối xứng trong khi dự đoán sai ở chỗ khác không theo kịp. Kết luận cho bản thảo: khoảng một nửa khoảng cách F1 tầng ký hiệu giữa our method và DSL chuẩn trên câu tiếng Anh là do lược đồ KG (tên quan hệ có chiều), phần còn lại mới là lỗi hiểu câu hỏi; phần lớn mức thu hẹp đến từ cặp impacts/impacted_by (M2 − M1), là cặp mà dữ liệu không coi là nghịch đảo, nên đây là nhận định về cách đặt tên quan hệ của FinReflectKG, không phải về tiên đề ontology. So với kỳ vọng D85 (5): F1 FT trên M2 0,715 (kỳ vọng 0,66–0,70: hơi vượt), thu hẹp 53% (30–60%: đạt), M1 bằng khoảng một nửa M2 (đạt), KB-BINDER gần như không đổi (đạt).

**Giới hạn.** F1 trên đồ thị gộp không so được với số chính; tập đáp án chuẩn đổi ở 9 truy vấn; tầng 2 không đánh giá; dòng DSL chuẩn chỉ tầng 1 là số mới tính ở đây. Mã `18adb93`; cờ `-dirty` trong `report.json` chỉ do ba tệp người dùng đã xóa trong cây làm việc chưa commit.
## 20. Ngưỡng từ chối của bộ nối thực thể, chỉ trong demo (D86; `scripts/d86_link_reject.py`, `results/finlogicqa/d86/`, 2026-11-08)

Ghi D86 trước khi sửa mã; ngưỡng chọn trên dev; tập test D78 chỉ đếm từ DSL đã lưu (không gọi LLM, không đổi `pred_*.jsonl`, không đổi số nào của 17). Mốc đúng của một điểm neo: thực thể nối được nằm trong `anchors` của truy vấn chuẩn (xấp xỉ: gộp cả lỗi do LLM viết tên thực thể khác).

**Dev** (1.626 điểm neo của cấu hình đóng băng trên (a), phủ định, (c), tiếng Việt (a), (c), 121 câu D75): 50 nối sai, trong đó **34 có điểm 100** (bí danh trùng khớp chính xác nhưng thực thể khác: "Information" → `goods:information` thay vì `sector`; "Virginia" → `place:virginia`; "Philip Morris" → `goods:philip morris` thay vì `co:pm`; hoặc LLM viết tên khác hẳn) nên ngưỡng điểm không bắt được 68% lỗi nối. 16 nối mờ sai: 11 có điểm đúng 90 (đặc tính WRatio khi một chuỗi nằm trong chuỗi kia: "UK" → `co:duk`, "Business" → `authority:small business administration`), 4 dưới 90, 1 ở 95; 8 nối mờ đúng: 2 ở 90, còn lại 92–98. Ngưỡng **từ chối dưới 91** bắt 15/16 nối mờ sai, mất 2/8 nối mờ đúng (D86 (2)).

**Test (chỉ đếm):**

| dòng | điểm neo | nối sai | sai, điểm 100 | sai, mờ | bị từ chối | từ chối đúng (liên kết sai) | từ chối nhầm (liên kết đúng) | câu bị từ chối |
|---|---|---|---|---|---|---|---|---|
| EN our method | 198 | 6 | 6 | 0 | 4 | 0 | 4 | 2 |
| EN chế độ nhanh | 198 | 3 | 3 | 0 | 3 | 0 | 3 | 2 |
| EN KB-BINDER | 153 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| VI our method | 202 | 10 | 8 | 2 | 6 | 2 | 4 | 4 |
| VI chế độ nhanh | 187 | 9 | 7 | 2 | 6 | 2 | 4 | 3 |
| tổng 7 dòng | 1.303 | 46 | 40 | 6 | 29 | 6 | 23 | 6 |

**Đọc: kết quả âm.** Trên test, ngưỡng bắt đúng 6/46 liên kết sai (đều tiếng Việt: "Birmingham, England" → `place:birmingham`, "Organization" → `authority:electric reliability organization`, "North Europe" → `goods:euro`, "event" → `company:2seventy bio`) và **từ chối nhầm 23 liên kết đúng** ở mọi dòng: tên viết tắt đúng của công ty nộp ("Mondelez" → `co:mdlz`, "Take-Two" → `co:ttwo`) cũng có điểm WRatio đúng 90 vì tên nằm trong tên hiển thị dài hơn ("Mondelez International"), cùng cơ chế với các nối sai "UK" → `co:duk`. Dev chỉ có 2 trường hợp đúng như vậy nên ngưỡng 91 trông tốt trên dev và không tổng quát. Kỳ vọng D86 (6) (bắt 2–4 trong 12 lỗi thực thể, từ chối nhầm 0–2) sai ở vế từ chối nhầm. Về 40/46 lỗi nối có điểm 100, ngưỡng điểm không có tác dụng theo cấu trúc; cách đúng là nối theo lớp của quan hệ (tách `sector:` với `goods:`, `co:` với `goods:`), ghi vào Hướng phát triển (D86 (5)).

**Trạng thái mã:** bản đầu cài theo D86 (3): `DemoKG.compile` gắn `rejected` + 3 ứng viên, `DemoEngine.run_dsl` trả lỗi `entity_rejected`, không chạy tầng 1/2. **Sửa đổi 2026-11-09** (người dùng đồng ý đề nghị đổi thành cảnh báo, ghi dưới D86): liên kết mờ dưới 91 nhận cảnh báo `low_score` kèm 3 ứng viên gần nhất, truy vấn vẫn chạy với liên kết điểm cao nhất (`DemoKG.compile`, `DemoEngine.run_dsl`, `app.js`, `i18n.js`, `tests/test_demo_kg.py`). Lý do: liên kết bị từ chối trên test phần lớn là đúng (23/29) và luôn là ứng viên đầu. `EntityLinker.link`, mã đo và mọi số ở trên không đổi.

## 21. Gói D91 trên tập kiểm tra mới 156 câu tiếng Anh (D91; `results/finlogicqa/d91/{run,report}/`, 2026-11-12)

**Thiết lập.** Tập kiểm tra 13 loại × 12 = 156 câu tiếng Anh (39 câu dự phòng của đợt D78 + 117 câu mới; tệp `data/finlogicqa/en_v1/questions_d91_test.jsonl`, sha256 `b3170558…`, người dùng chốt ở D91 (t)). Mã đóng băng tại `18f2e80` (mã băm ở `results/finlogicqa/d91/freeze.md`, kiểm lại trước lượt chạy: 47/47 tệp trùng). **Một lượt chạy, một hạt giống (hạt giống 0), không chạy tập câu mẫu** (ngoại lệ D91 (s) theo quyết định của người dùng trước khi có số nào). Lượt chạy: `d91_llm.sh` 07:40 → 09:20 (ước ghi trước 1,5–1,8 giờ), `d91_docker.sh` 3 phút, `d91_report.sh` 13 phút; báo cáo cho **đúng 9 cảnh báo đã ghi trước** (4 dòng và 4 phép so của hạt giống 1, 2; phép so trên tập câu mẫu), không có cảnh báo khác. Dòng "tầng dự đoán có H": `h_fallback` = 0 (không câu nào lùi về B2). Macro theo 13 loại; KTC 95% bootstrap phân tầng theo loại (10.000 lần, hạt giống 20261103). Đáp án chuẩn tính trên đồ thị gộp mức M2; số trên đồ thị gốc ở dòng `@goldG` của `report/report.md`.

Các dòng: **bản mới** = bản đóng băng `92feb79` + A (đồ thị gộp M2 ở tầng ký hiệu) + B (đảo chiều theo kết quả thực thi) + C (giới hạn độ sâu ngoặc của ngữ pháp) + E (bỏ luật H3); **bản đóng băng trên đồ thị gộp** = DSL của bản đóng băng, chấm và thực thi trên cùng đồ thị gộp, hai luật; **bản đóng băng nguyên trạng** = đồ thị gốc, ba luật (như D78); **kiểu KB-BINDER(6)-R, chạy bằng Qwen3-8B** trên đồ thị gộp; **DSL chuẩn (trần)**.

### 21.1. Số chính

| dòng | khớp chính xác gộp | khớp chặt | khớp thực thi | F1 tầng ký hiệu | F1 hai tầng | Hits@1 |
|---|---|---|---|---|---|---|
| bản mới | **0,846** [0,788; 0,897] | 0,705 | 0,872 | **0,743** [0,692; 0,794] | 0,596 [0,556; 0,636] | 0,853 |
| bản đóng băng, đồ thị gộp | 0,853 [0,795; 0,904] | 0,712 | 0,872 | 0,737 [0,685; 0,789] | 0,590 | 0,853 |
| bản đóng băng nguyên trạng (đồ thị gốc, 3 luật) | 0,712 (= khớp chặt) | 0,712 | 0,731 | 0,597 [0,536; 0,658] | 0,503 | 0,795 |
| kiểu KB-BINDER(6)-R, Qwen3-8B | 0,731 [0,667; 0,795] | 0,679 | 0,731 | 0,670 [0,614; 0,724] | – | – |
| bản mới, chế độ nhanh (không suy nghĩ) | 0,699 | 0,635 | 0,731 | 0,616 | 0,522 | 0,724 |
| bản mới, tầng dự đoán có H | 0,846 | 0,705 | 0,872 | 0,743 | 0,592 | 0,846 |
| DSL chuẩn (trần) | 0,968 | 0,968 | 0,968 | 0,806 | 0,645 | 0,904 |

Bản đóng băng nguyên trạng ra gần số D78 (khớp chặt 0,712 so với 0,654; F1 hai tầng 0,503 so với 0,510; Hits@1 0,795 so với 0,798), tức tập mới không dễ hơn rõ rệt ở phần thực thi. Thời gian bộ phân tích: bản mới 15,8 giây mỗi câu, chế độ nhanh 0,9 giây, kiểu KB-BINDER 5,7 giây. Dòng kiểu KB-BINDER không ra đáp án ở 28/156 câu.

### 21.2. Ba phép so ghi trước

| phép so | chỉ số | hiệu | KTC 95% | đọc |
|---|---|---|---|---|
| **Q1** bản mới − bản đóng băng (cùng đồ thị gộp) | khớp chính xác gộp | **−0,006** | [−0,019; +0,000] | **không đủ cỡ mẫu để kết luận** |
| **Q2** bản mới − kiểu KB-BINDER(6)-R | F1 tầng ký hiệu | **+0,073** | [+0,024; +0,125] | **dương** |
| **Q3** bản đóng băng trên đồ thị gộp − nguyên trạng (cùng đáp án chuẩn M2) | F1 tầng ký hiệu | **+0,140** | [+0,099; +0,184] | **dương** |
| Q3, mỗi dòng chấm theo đáp án chuẩn của đồ thị mình | F1 tầng ký hiệu | +0,124 | [+0,083; +0,167] | dương |
| Q3 tách: phần gộp đồ thị (đồ thị gộp − đồ thị gốc, đều hai luật) | F1 tầng ký hiệu | +0,137 | [+0,095; +0,181] | dương |
| Q3 tách: phần bỏ H3 (đồ thị gốc hai luật − ba luật) | F1 tầng ký hiệu | +0,003 | [+0,000; +0,007] | rất nhỏ |

**Cách đọc.**

1. **Phần của bộ phân tích (Q1): bản mới không hơn bản đóng băng.** Hai bản cho DSL trùng nguyên văn ở 151/156 câu; chỉ một câu đổi kết quả (`n096`, bản mới sai, xem 21.5). Hai thay đổi phía bộ phân tích của gói (B, C) không đem lại gì trên tập này.
2. **Toàn bộ phần tăng là của đồ thị gộp (Q3), không phải cải thiện của bộ phân tích.** F1 tầng ký hiệu 0,597 → 0,737 với cùng một bộ DSL. Phần bỏ H3 gần như không đóng góp (+0,003). Lưu ý: gộp mức M2 soi gương cả lỗi của cạnh gốc (mẫu kiểm 100 cạnh, một lượt đọc, do mô hình, không có người: `impacts` đúng 5/30, `impacted_by` 27/30, `regulates` 8/20, `subject_to` 8/20), và đáp án chuẩn cũng tính trên đồ thị gộp đó; số tăng này đo "truy vấn chạy ra đúng tập mà đồ thị gộp cho", không đo độ đúng của cạnh.
3. **So với dòng kiểu KB-BINDER (Q2): dương**, +0,073 F1 tầng ký hiệu; về khớp chính xác gộp +0,115 [+0,045; +0,186] (phép so phụ). Bản đóng băng trên cùng đồ thị gộp cũng cách dòng kiểu KB-BINDER cỡ đó (F1 0,737 so với 0,670; mô tả, không có phép so ghi trước), nên khoảng cách này là của bộ phân tích có suy nghĩ và vòng kiểm tra nói chung, không phải của gói D91. Việc lấy F1 tầng ký hiệu làm phép so chính là quyết định sau khi thấy số D78 (ở D78 dòng KB-BINDER có F1 0,550 so với 0,510 của hệ thống hai tầng).
4. Theo loại, dòng kiểu KB-BINDER kém hẳn ở chuỗi và giao (`3p` 0,250, `pi` 0,500, `2i` 0,583, `2p` 0,667 so với 0,833–1,000 của bản mới) nhưng nhỉnh hơn ở hợp và phủ định (`2u` 0,917 so với 0,750; `2in`, `3in`, `inp`, `up` hơn 1 câu mỗi loại).

### 21.3. Các phép so phụ

| phép so | chỉ số | hiệu | KTC 95% | đọc |
|---|---|---|---|---|
| bước sửa chiều B trên bản mới (cùng DSL, có − không) | khớp chính xác gộp / khớp thực thi / F1 | 0,000 | [0,000; 0,000] | không đổi câu nào |
| B đặt lên bản đóng băng | F1 tầng ký hiệu | +0,004 | [+0,000; +0,012] | không đủ cỡ mẫu |
| mức gộp M1 thay M2 | F1 tầng ký hiệu | −0,047 | [−0,078; −0,021] | âm (M2 hơn M1) |
| còn luật H3 | F1 tầng ký hiệu | −0,003 | [−0,008; −0,000] | âm, rất nhỏ |
| **tầng dự đoán có H − không H** | F1 hai tầng | **−0,004** | [−0,010; +0,001] | **không đủ cỡ mẫu; H không có lợi** |
| tầng dự đoán có H − không H | recall đáp án khó hai tầng | −0,005 | [−0,038; +0,028] | không đủ cỡ mẫu |
| tầng dự đoán có H − không H | Hits@1 | −0,006 | [−0,026; +0,013] | không đủ cỡ mẫu |

- **B (đảo chiều theo kết quả thực thi):** đảo ở 3 câu (`t077`, `n046`, `n058`), không câu nào đổi khớp, khớp thực thi hay F1. Lý do nhìn từ lỗi: B chỉ ra tay khi một bước chiếu chạy ra rỗng, còn ở các lỗi chiều còn lại (`impacts` / `impacted_by`) từng bước chiếu vẫn ra tập không rỗng trên đồ thị gộp. Trên chế độ nhanh B đảo ở 15 câu (số tác dụng riêng ở dòng đó không có phép so ghi trước).
- **Dòng có H:** dừng sau 1 đoạn ở 78 câu, 2 đoạn ở 77 câu; chậm hơn 5,5 lần ở tầng dự đoán (0,375 so với 0,068 giây mỗi câu). **Cấu hình triển khai giữ tắt H.**
- **Chế độ suy nghĩ (mô tả, không có phép so ghi trước):** khớp chính xác gộp 0,846 so với 0,699 của chế độ nhanh; 31 câu chỉ bản có suy nghĩ đúng, 8 câu chỉ chế độ nhanh đúng.

### 21.4. Đối chiếu kỳ vọng ghi trước (D91 (15))

| kỳ vọng | ghi trước | thực tế | nhận xét |
|---|---|---|---|
| tỉ lệ bỏ câu | ≤ 10% | 0% | đúng |
| khớp chính xác gộp, bản đóng băng | 0,78 (0,68–0,86) | 0,853 | trong khoảng, sát cận trên |
| khớp chính xác gộp, bản mới | 0,80 (0,70–0,88) | 0,846 | trong khoảng |
| **Q1** | +0,02 (−0,03; +0,07), KTC chứa 0 (khoảng 70%) | −0,006 [−0,019; +0,000] | KTC chứa 0 như dự đoán; **dấu ngược với điểm ước** |
| khớp chặt, bản đóng băng | 0,62 (0,52–0,72) | 0,712 | trong khoảng, sát cận trên |
| F1 tầng ký hiệu, bản mới | 0,68 (0,58–0,77) | 0,743 | trong khoảng, cao hơn điểm ước |
| F1 tầng ký hiệu, kiểu KB-BINDER | 0,60 (0,50–0,70) | 0,670 | trong khoảng, cao hơn điểm ước |
| **Q2** | +0,07, KTC chứa 0 (khoảng 50%) | +0,073 [+0,024; +0,125] | đúng điểm ước; KTC không chứa 0 |
| **Q3** (cùng đáp án chuẩn) | +0,06 (+0,02; +0,11), không chứa 0 | +0,140 [+0,099; +0,184] | **lệch: lớn hơn hai lần, ngoài khoảng dự đoán** |
| trần DSL chuẩn, F1 tầng ký hiệu | khoảng 0,80 | 0,806 | đúng |
| trần DSL chuẩn, F1 hai tầng | khoảng 0,61 | 0,645 | cao hơn 0,035 |
| H: hiệu F1 hai tầng | dưới 0,01 về trị tuyệt đối, KTC chứa 0 | −0,004 [−0,010; +0,001] | đúng |
| **B sửa đúng / sửa nhầm** | 2–6 / 0–2 câu | 0 / 0 | **lệch: B không sửa được câu nào** |
| hai nhóm câu lệch nhau | dưới 0,08 | 0,068 (khớp chính xác gộp) | đúng, sát ngưỡng |
| dao động ba hạt giống | khoảng ±0,02 | không đo | chỉ một hạt giống (D91 (s)) |
| Q1 trên tập câu mẫu | cùng dấu | không đo | tập câu mẫu không chạy (D91 (s)) |

Một điều khác với ghi nhận ở vòng phát triển (D91 (p)): ở đó hai bản cùng hạt giống chỉ trùng DSL nguyên văn 67–81/104 câu; ở lượt này trùng 151/156. Nguyên nhân chưa tìm hiểu (ở vòng phát triển dòng bản đóng băng lấy từ bộ đệm của lượt D78, ở đây cả hai dòng được gọi mới trong cùng một phiên máy chủ mô hình); không ảnh hưởng tới số, chỉ có nghĩa Q1 ở lượt này ít lẫn dao động lấy mẫu.

### 21.5. Theo nhóm câu, theo loại, số trên 155 câu

**39 câu cũ và 117 câu mới (chỉ mô tả, không KTC):**

| dòng | nhóm | n | khớp chính xác gộp | khớp chặt | khớp thực thi | F1 tầng ký hiệu |
|---|---|---|---|---|---|---|
| bản mới | 39 câu cũ | 39 | 0,897 | 0,692 | 0,923 | 0,772 |
| bản mới | 117 câu mới | 117 | 0,829 | 0,709 | 0,855 | 0,733 |
| bản đóng băng, đồ thị gộp | 39 câu cũ | 39 | 0,897 | 0,692 | 0,923 | 0,772 |
| bản đóng băng, đồ thị gộp | 117 câu mới | 117 | 0,838 | 0,718 | 0,855 | 0,725 |
| kiểu KB-BINDER | 39 câu cũ | 39 | 0,821 | 0,692 | 0,821 | 0,727 |
| kiểu KB-BINDER | 117 câu mới | 117 | 0,701 | 0,675 | 0,701 | 0,650 |

Nhóm câu mới thấp hơn ở cả ba dòng; chênh lớn nhất ở dòng kiểu KB-BINDER (0,12 khớp chính xác gộp). Năm câu ở trần của bộ nối thực thể (dưới đây) đều thuộc nhóm mới.

**Theo loại (khớp chính xác gộp):**

| dòng | 1p | 2p | 3p | 2i | 3i | ip | pi | 2u | up | 2in | 3in | inp | pin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bản mới | 0,917 | 0,917 | 0,833 | 1,000 | 0,917 | 0,833 | 0,833 | 0,750 | 0,833 | 0,833 | 0,750 | 0,833 | 0,750 |
| bản đóng băng, đồ thị gộp | 0,917 | 0,917 | 0,833 | 1,000 | 0,917 | 0,833 | 0,833 | 0,750 | 0,917 | 0,833 | 0,750 | 0,833 | 0,750 |
| kiểu KB-BINDER | 0,833 | 0,667 | 0,250 | 0,583 | 0,750 | 0,667 | 0,500 | 0,917 | 0,917 | 0,917 | 0,833 | 0,917 | 0,750 |
| DSL chuẩn | 0,917 | 0,917 | 1,000 | 1,000 | 1,000 | 0,917 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 0,917 | 0,917 |

**Bỏ `n046` (`d91-3i#2171`, truy vấn tương đương một truy vấn của dữ liệu D72; D91 (q), (t)), 155 câu** (`report/sens_155.md`, tính lại từ điểm từng câu đã lưu bằng `helper_scripts/sens_drop.py`; không chạy thêm gì): bản mới khớp chính xác gộp 0,853, F1 tầng ký hiệu 0,748; Q1 −0,006 [−0,019; +0,000]; Q2 +0,074 [+0,024; +0,123]; Q3 +0,142 [+0,099; +0,187]; có H − không H −0,004 [−0,010; +0,001]. **Không kết luận nào đổi.** (`n046` là câu bản mới làm sai.)

### 21.6. Phân tích lỗi: 24 câu bản mới sai về khớp chính xác gộp

Danh sách đầy đủ kèm DSL chuẩn và DSL của ba dòng: `report/error_dump.md` (sinh bằng `helper_scripts/err_dump.py`). Phân loại do Claude đọc từng câu, chưa có người duyệt.

| nhóm lỗi | số câu | câu |
|---|---|---|
| (a) DSL đúng, tên điểm neo nối sang nút khác (trần của bộ nối; DSL chuẩn cũng trượt) | 4 | `n009`, `n019`, `n122`, `n133` |
| (b) mô hình đổi hoặc rút gọn tên điểm neo | 3 | `t121`, `n104`, `n137` |
| (c) nhầm chiều cặp `impacts` / `impacted_by` | 4 | `t119`, `n026`, `n085`, `n100` |
| (d) nhầm chiều quan hệ khác, hoặc gắn nhầm biến | 4 | `n046`, `n058`, `n129`, `n141` |
| (e) chọn sai quan hệ | 1 | `t076` |
| (f) sai cấu trúc (thiếu bước, thêm nhánh, nhầm ∧/∨, biến thừa) | 6 | `t077`, `n024`, `n064`, `n078`, `n086`, `n111` |
| (g) viết khác dạng nhưng tương đương về lô-gic (phân phối phép hợp); khớp thực thi đúng | 2 | `n090`, `n096` |

Ví dụ:

- (a) `n009` "Who operates in PJM?": DSL trùng DSL chuẩn nguyên văn, nhưng "PJM" không nối vào nút chuẩn (nhiều khả năng do tên trùng giữa các lớp thực thể như đã thấy ở D86; chưa mở từng ca). Năm câu mà chính DSL chuẩn cũng trượt (`n009`, `n019`, `n058`, `n122`, `n133`; tên "PJM", "Virginia", "Legal", "Mutual Fund", "Cloud") là lý do trần khớp chính xác chỉ 0,968.
- (b) `n104` "…that America does not?": mô hình viết "United States" thay cho "America" (điểm neo chuẩn là nút "America"). `t121`: câu hỏi viết "CenterPoint", mô hình giữ nguyên, nút đúng là "CenterPoint Energy". `n137`: "Salt Lake City, Ut" bị viết thành "…, Utah".
- (c) `n100` "What impacts Assurant but isn't something EOG Resources depends on?": chuẩn `impacted_by("Assurant", Y)`, mô hình viết `impacts("Assurant", Y)`. Đây là nhóm lỗi mà gộp đồ thị không cứu được (hai cách viết khác nghĩa) và B không bắt được (từng bước chiếu vẫn ra tập không rỗng). Dòng kiểu KB-BINDER làm đúng 2/4 câu của nhóm này (`t119`, `n100`).
- (d) `n129` "…counting only those not subject to the U.S. Treasury Yield Curve": phủ định bị gắn vào biến đáp án thay vì biến trung gian. `n141`: đảo vai biến đáp án và biến trung gian.
- (e) `t076` "What requirements are shared between…": mô hình chọn `subject_to`, chuẩn là `depends_on` (câu thuộc bốn câu mơ hồ nhẹ; cả ba dòng đều sai).
- (f) `n064` "…subject to a Non-u.s. Jurisdiction…": mô hình đọc tên thực thể "Non-u.s. Jurisdiction" thành phủ định của "U.S. Jurisdiction". `n086` "…together with everything it is subject to": viết ∧ thay cho ∨. `n024`: bỏ mất một bước của chuỗi ba bước. `n078`: bản mới sinh một truy vấn không liên quan (bản đóng băng sai kiểu (c) ở cùng câu).
- (g) `n096`: bản mới viết `(A ∧ C) ∨ (B ∧ C)` thay cho `C ∧ (A ∨ B)`; đáp án đúng, nhưng khớp chính xác gộp không gộp dạng phân phối. Đây là câu duy nhất tạo ra Q1 = −0,006.

Khớp thực thi đúng mà khớp chính xác gộp sai ở 4 câu (`t077`, `n046`, `n090`, `n096`); ở `n046` là do truy vấn chuẩn và truy vấn sinh ra cùng cho tập rỗng ở tầng ký hiệu (truy vấn này không có đáp án dễ), không phải do DSL đúng nghĩa.

**Bốn câu mơ hồ nhẹ (đã hứa nêu riêng trước lượt chạy):** `t064` đúng theo khớp chính xác gộp (sai khớp chặt vì chiều của `partners_with`, quan hệ đối xứng); `t076` **sai** ở cả bản mới, bản đóng băng và dòng kiểu KB-BINDER, đúng chỗ mơ hồ đã nêu (chữ "requirements" không nói rõ `depends_on`); `t142` đúng; `n048` đúng. Bỏ `t076` không đổi kết luận nào (câu sai ở mọi dòng).

### 21.7. Giới hạn phải nêu khi dùng các số này

- **Một hạt giống, một lần chạy.** Không có cách đọc "ổn định theo hạt giống"; ở D84 khớp chính xác dao động khoảng ±0,02 giữa các hạt giống, cùng cỡ với Q1.
- **Tập câu mẫu không chạy**: phép đo phụ D91 (9) không có; Q1 chỉ có trên 156 câu.
- **Phần tăng do đồ thị gộp không phải cải thiện của bộ phân tích**; gộp M2 soi gương lỗi của cạnh gốc và đáp án chuẩn tính trên chính đồ thị gộp.
- Bỏ H3 và việc lấy F1 tầng ký hiệu làm phép so chính với dòng kiểu KB-BINDER là quyết định sau khi thấy số D78.
- Dòng mốc là **kiểu** KB-BINDER(6)-R chạy bằng Qwen3-8B, không phải hệ thống gốc (bài gốc dùng Codex).
- Một truy vấn chính (`n046`) tương đương một truy vấn của dữ liệu D72; đã báo số trên 155 câu.
- Khớp chính xác gộp không gộp nhánh lặp và không gộp dạng phân phối của phép hợp (2 câu nhóm (g)).
- Người dùng đã biết kiểu câu gây lỗi của bộ phân tích khi viết 117 câu mới; 39 câu cũ viết ở đợt D78; `t141` người dùng viết lại sau khi Claude kiểm nghĩa.
- **Cách gọi nguồn gốc câu của tập này** (chốt 2026-11-12, D91 (x)): "câu do người dùng viết (theo lời người dùng: viết tay, không dùng công cụ AI; Claude không kiểm độc lập được); 39 câu là câu dự phòng đã viết ở D78; câu `t141` người dùng viết lại sau lượt kiểm nghĩa của Claude".
- Số tiếng Việt và số của tầng dự đoán trên đồ thị gốc không đổi; lượt này chỉ có tiếng Anh.
