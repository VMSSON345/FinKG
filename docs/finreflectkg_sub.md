# FinReflectKG-sub (Giai đoạn 2B): thống kê và đề xuất bộ lọc

**Ngày:** 03/11/2026
**Trạng thái:** đã thống kê; **bộ lọc đã chốt 2026-11-03** theo cả bốn khuyến nghị ở mục 6 (`docs/decisions.md` D8).
**Cập nhật 2026-11-03 (phiên 3):** đã gộp tên, bỏ tên chung chung, k-core, chia tập, sinh truy vấn (mục 7–9). **Chưa đóng băng `v1`**: chờ người dùng duyệt nhãn kiểm tra 100 bộ ba (mục 8).
**Tái lập:** `python scripts/finreflectkg_stats.py --years 2022 2024` (env `finkg`), đầu ra ở `data/interim/finreflectkg_stats/{report.md, stats.json, registrant_alias.tsv}`. Dữ liệu: HF `domyn/FinReflectKG` revision `81819dfb` (`docs/data_card.md`).

## 1. Tóm tắt

- Dữ liệu đọc lười bằng DuckDB, không nạp toàn bộ vào pandas. Cửa sổ 2022–2024 (năm nộp 10-K) có 4,92 triệu dòng, 743 mã, mỗi năm khoảng 480–500 mã.
- **Nhiễu lớn hơn dự kiến**: tên quan hệ là chuỗi tự do; lemmatize làm hỏng mã chứng khoán; nhiều thực thể là tên chung chung hoặc **bịa** do LLM chép ví dụ trong prompt (`lithium` được 318 công ty nhắc nhưng chỉ 8% có trong đoạn nguồn; `john doe`, `product x`, `supplier x`, `abc corp`: 0%).
- **Cấu trúc hình sao quanh công ty nộp báo cáo**: 94% cạnh có một đầu là công ty nộp; khoảng 80% nút có bậc 1; cạnh công ty–công ty giữa hai công ty nộp chỉ 1,6–2,6 nghìn. Khác FinKG-VN, đồ thị vẫn liên thông khi bỏ hub (LCC ≈ 99%) vì các công ty nộp chia sẻ nút sản phẩm, sự kiện, nguyên liệu, địa lý.
- Bộ lọc ứng viên khuyến nghị (V4 + k-core k=2): khoảng **19,8 nghìn thực thể, 120 nghìn cạnh, 17 quan hệ có ≥ 300 cạnh**, nằm trong mục tiêu 10–30 nghìn thực thể của kế hoạch. Các số này sẽ đổi sau bước gộp biến thể tên.

## 2. Toàn bộ dữ liệu

| | Giá trị |
|---|---|
| Dòng | 17.513.372 |
| Mã | 743 (mỗi năm 380–504) |
| Giá trị `relationship` khác nhau | 30.535 (lược đồ có 29) |
| Giá trị `entity_type` / `target_type` khác nhau | 293 / 9.551 (lược đồ có 24) |

Năm 2022 / 2023 / 2024: 1,59 / 1,66 / 1,68 triệu dòng; 481 / 499 / 500 mã. `year` là năm gắn với file 10-K (tên `<TICKER>_10k_<year>.pdf`), không phải năm của sự kiện. **Sửa 2026-11-06 (D73, ghi chú (1)):** trước đây ghi là "năm nộp", nhưng nhãn này không thống nhất: trang bìa `XOM_10k_2022` là năm tài chính 2021 (nộp 2022), còn `XOM_10k_2023`/`_2024` là năm tài chính 2023/2024 (nộp 2024/2025); `AAPL_10k_2023` và `GEV_10k_2023` là năm tài chính 2024. Cửa sổ 2022–2024 vì vậy gồm 10-K nộp 2022–2025, kỳ kết thúc 2021–2024, và có thể thiếu hoặc trùng một năm tài chính ở vài công ty.

## 3. Chất lượng dữ liệu (cửa sổ 2022–2024)

| Vấn đề | Số đo | Xử lý đề xuất |
|---|---|---|
| Tên quan hệ lệch lược đồ | 78,4% dòng khớp đúng tên; 88,2% sau khi gộp biến thể lemma (`supply`→`supplies`, `face`→`faces`, `have_stake_in`→`has_stake_in`) | bảng ánh xạ `relation_alias_map()`; bỏ phần còn lại |
| Lemmatize hỏng mã công ty nộp | 3,9% dòng `ORG` (`ms`→`m`, `cvs`→`cv`, `are`→`be`, `has`→`have`, `hes`→`he`) | lấy công ty nộp từ cột `ticker` |
| Đoạn nguồn rỗng | 1,5% dòng | coi là không kiểm chứng được |
| Tên COMP chung chung (`supplier`, `key customer`, `third party`…) | 707 tên, 8,7% lượt nhắc COMP | bỏ bằng danh sách mẫu `is_generic_name()` |
| Tên không có trong đoạn nguồn (< 20% lượt nhắc có trong nguồn) | 18.195 tên COMP, 20,6% lượt nhắc COMP | lọc theo nguồn (mục 6, câu hỏi 3) |
| Gộp tên COMP về mã công ty nộp | chỉ 5,4% lượt nhắc COMP gộp được, dùng tên pháp lý trên trang bìa 10-K (603/743 mã có tên) | bảng bí danh tốt hơn ở bước 2B.3 |

Phép kiểm "có trong nguồn": chuẩn hóa cả tên và đoạn văn về `[a-z0-9]` (giải mã `&amp;`) rồi tìm chuỗi con. Lần đầu dùng chuỗi con thô cho kết quả quá chặt (`Ernst &amp; Young LLP` không khớp `ernst & young llp`); đã sửa trước khi lập bảng này. Vẫn còn âm tính giả: viết tắt (`U.S.`), lemma số nhiều `-ies` (`subsidiaries` → `subsidiary`). Tỉ lệ có trong nguồn theo quan hệ: 0,04–0,76; thấp nhất ở các quan hệ về giá cổ phiếu (`stock_rise_due_to` 0,04, `stock_decline_due_to` 0,09).

Các nút được nhiều công ty nhắc nhất cho thấy mức độ chung chung ở mọi loại, không chỉ COMP:

| Loại | Nút được nhiều công ty nộp nhắc nhất (số công ty) |
|---|---|
| PRODUCT | new product line (186), new product (184), product (183), technology (158), product x (112) |
| PERSON | ceo (287), employee (186), key personnel (157), john doe (106) |
| LOGISTICS | supply chain (279), supplier (186), logistics provider (185), equipment (162) |
| EVENT | covid-19 pandemic (467), covid-19 (466), natural disaster (456), pandemic (421) |
| RAW_MATERIAL | raw material (330), lithium (309), steel (142), natural gas (131) |
| GPE | united state (504), europe (475), … u.s . (340) |
| ORG_REG | sec (492), pcaob (211), irs (149), security and exchange commission (130) |

Biến thể cùng một thực thể (`united state`/`u.s .`, `sec`/`security and exchange commission`, `nyse`/`new york stock exchange`, `covid-19`/`covid-19 pandemic`) phải gộp ở bước 2B.3.

## 4. Quan hệ (sau khi gộp biến thể lemma)

Rút gọn từ `report.md` mục 3. "Có trong nguồn" = tỉ lệ dòng có tên đích trong đoạn nguồn.

| Quan hệ | Dòng | Cặp khác nhau | Có trong nguồn | Kiểu phổ biến | Ghi chú |
|---|---|---|---|---|---|
| discloses | 2.094.149 | 1.051.408 | 0,45 | ORG>FIN_METRIC | bình luận, bỏ |
| depends_on | 283.007 | 214.292 | 0,57 | ORG>FIN_METRIC | giữ khi đích có cấu trúc |
| negatively_impacts | 274.249 | 211.355 | 0,44 | ORG>FIN_METRIC | bình luận, bỏ |
| subject_to | 245.901 | 180.612 | 0,49 | ORG>REGULATORY_REQUIREMENT | giữ khi đích là ORG_REG/ORG_GOV |
| impacted_by | 185.430 | 141.004 | 0,48 | ORG>RISK_FACTOR | giữ khi đích là EVENT… |
| has_stake_in | 156.514 | 97.891 | 0,58 | ORG>SEGMENT | giữ |
| operates_in | 120.783 | 65.287 | 0,71 | ORG>GPE | giữ (hub địa lý) |
| produces | 74.865 | 52.627 | 0,66 | ORG>PRODUCT | giữ |
| partners_with | 39.770 | 26.527 | 0,64 | ORG>COMP | giữ |
| supplies | 25.524 | 19.889 | 0,61 | ORG>PRODUCT | giữ |
| competes_with (ngoài lược đồ) | 16.710 | 12.107 | 0,58 | ORG>COMP | câu hỏi 1 |
| acquires (ngoài lược đồ) | 8.891 | 6.200 | 0,71 | ORG>COMP | câu hỏi 1 |
| causes_shortage_of | 1.324 | 1.224 | 0,58 | EVENT>RAW_MATERIAL | giữ, nhỏ |

## 5. Các biến thể bộ lọc và cấu trúc đồ thị

Nút: công ty nộp = mã (`co:<ticker>`); tên COMP gộp về mã nếu khớp tên trang bìa, nếu không giữ khóa tên đã bỏ hậu tố pháp lý; loại khác giữ nguyên tên (`product:<tên>`). Cạnh = bộ ba khác nhau gộp qua 3 năm. "Hub" = GPE, SECTOR, FIN_MARKET, ORG_REG, ORG_GOV.

- **V0**: 29 quan hệ chuẩn, mọi loại thực thể.
- **V1**: 16 quan hệ cấu trúc (`has_stake_in, supplies, depends_on, partners_with, invests_in, produces, operates_in, member_of, regulates, involved_in, impacted_by, causes_shortage_of, introduces, subject_to, impacts, announces`) và 12 loại thực thể (`ORG, COMP, ORG_GOV, ORG_REG, GPE, PERSON, PRODUCT, SECTOR, RAW_MATERIAL, EVENT, FIN_MARKET, LOGISTICS`).
- **V2** = V1 bỏ tên COMP chung chung. **V3** = V2 chỉ giữ bộ ba có cả hai tên trong đoạn nguồn. **V4** = V3 thêm `competes_with`, `acquires`.

| Biến thể | Nút | Cạnh | Bậc trung vị / p99 / max | Nút bậc 1 | LCC | LCC bỏ hub | Cạnh có công ty nộp | Cạnh giữa 2 công ty nộp | Nút không phải công ty nộp, ≥ 2 công ty nhắc |
|---|---|---|---|---|---|---|---|---|---|
| V0 | 1.094.050 | 2.810.602 | 1 / 25 / 12.536 | 79,6% | 99,7% | 99,1% | 92,4% | 2.924 | 183.700 |
| V1 | 171.717 | 352.527 | 1 / 21 / 2.237 | 81,7% | 99,5% | 98,5% | 94,1% | 2.630 | 24.521 |
| V2 | 171.194 | 343.423 | 1 / 20 / 2.221 | 81,8% | 99,5% | 98,5% | 94,1% | 2.431 | 24.268 |
| V3 | 102.118 | 210.579 | 1 / 26 / 1.814 | 80,8% | 99,5% | 98,6% | 93,9% | 1.628 | 14.696 |
| V4 | 105.740 | 218.840 | 1 / 25 / 1.820 | 80,7% | 99,5% | 98,7% | 94,0% | 2.176 | 15.411 |

k-core (nút / cạnh / số quan hệ ≥ 300 cạnh / số công ty nộp còn lại):

| Biến thể | k=2 | k=3 | k=5 | k=10 |
|---|---|---|---|---|
| V2 | 30.247 / 187.180 / 16 / 569 | 14.522 / 151.280 / 16 / 544 | 6.782 / 121.903 / 16 / 525 | 3.018 / 94.410 / 15 / 508 |
| V3 | 19.057 / 116.165 / 15 / 565 | 9.064 / 93.059 / 15 / 540 | 4.263 / 74.454 / 15 / 521 | 1.994 / 57.691 / 15 / 504 |
| V4 | 19.808 / 120.499 / 17 / 577 | 9.409 / 96.254 / 17 / 550 | 4.392 / 76.622 / 16 / 524 | 2.026 / 58.989 / 16 / 506 |

Thành phần loại nút của V4, k=2: công ty 5.929, sản phẩm 4.134, GPE 2.258, người 1.849, logistics 1.376, sự kiện 1.358, nguyên liệu 943, cơ quan quản lý 745, ngành 614, thị trường tài chính 414, cơ quan chính phủ 188.

### 5.1. Phản biện: đồ thị này có "phức" thật không?

- Gần như mọi cạnh xuất phát từ một công ty nộp (94%). Đồ thị gần như **hai phía**: ~550 công ty nộp ở một phía, các nút chia sẻ (sản phẩm, sự kiện, địa lý…) ở phía kia. Truy vấn `2p`/`3p` vì vậy chủ yếu có dạng công ty → nút chung → công ty khác → …, ví dụ "công ty cùng chịu tác động của một sự kiện với X". Chuỗi kiểu nhà cung cấp của nhà cung cấp hầu như không có, vì chỉ 5,4% lượt nhắc COMP gộp được về một công ty nộp.
- Nhiều nút chung là khái niệm rộng (`covid-19 pandemic`, `natural disaster`, `supply chain`). Chúng tạo liên thông nhưng làm truy vấn nhiều bước bớt ý nghĩa và có tập đáp án rất lớn (sẽ bị loại bởi ngưỡng ≤ 100 đáp án).
- Hệ quả cho RQ3 (tổng quát hóa 4–5 bước): truy vấn sâu trên đồ thị hai phía dễ thành chuỗi "nhảy qua lại" lặp lại; nên báo cùng với FB15k-237+H (có sẵn `4p`, `4i`) để không chỉ dựa vào KG này.
- Cách giảm rủi ro: (a) gộp COMP về mã tốt hơn (tên thường gọi như `google`→`googl`, `jpmorgan chase`→`jpm`) để tăng cạnh công ty–công ty; (b) bỏ các nút chung chung ở mọi loại; (c) khi sinh truy vấn, báo riêng số truy vấn chỉ đi qua quan hệ công ty–công ty, như đã làm ở pilot VN.

## 6. Các quyết định cần người dùng chốt

Mỗi mục là một quyết định riêng. **Người dùng đã chọn theo khuyến nghị ở cả bốn mục (2026-11-03, D8).**

1. **Có thêm `competes_with` và `acquires` (ngoài lược đồ 29 quan hệ) không?** Khuyến nghị: thêm. Đây là hai quan hệ công ty–công ty, loại cạnh đang thiếu nhất (cạnh giữa hai công ty nộp tăng 1.628 → 2.176), tỉ lệ có trong nguồn 0,58 và 0,71. Nhược điểm: lệch khỏi lược đồ công bố, phải ghi rõ trong khóa luận.
2. **Có giữ loại `PERSON` không?** Khuyến nghị: bỏ. Người chủ yếu là nút lá của một công ty; người được nhiều công ty nhắc là chức danh chung (`ceo`, `key personnel`) hoặc bịa (`john doe`, 0% có trong nguồn). Quan hệ duy nhất mang người là `announces` (bổ nhiệm), ít giá trị cấu trúc.
3. **Có lọc theo nguồn (chỉ giữ bộ ba có cả hai tên trong đoạn nguồn) không?** Khuyến nghị: có. Loại bỏ được các thực thể bịa có hệ thống (`lithium`, `abc corp`, `supplier a`); đổi lại mất khoảng 39% cạnh của V2, trong đó có âm tính giả do viết tắt và lemma. Ước lượng độ chính xác sau lọc bằng kiểm tra tay 100 bộ ba (kế hoạch 2B.4).
4. **Ngưỡng k-core.** Khuyến nghị: k=2 (khoảng 19,8 nghìn nút, 120 nghìn cạnh với V4), thay vì k=3 trong kế hoạch. k=3 chỉ còn khoảng 9,4 nghìn nút, dưới mục tiêu 10–30 nghìn. Lưu ý: số này sẽ giảm sau khi gộp biến thể tên và bỏ nút chung chung ở mọi loại.

Các bước sau khi chốt (theo `docs/plan.md` 2B): gộp biến thể tên (bảng bí danh từ trang bìa 10-K + luật + rapidfuzz, ghi `alias.tsv`); mở rộng danh sách tên chung chung cho mọi loại; k-core; kiểm tra tay 100 bộ ba; chia 90/5/5; sinh 14 loại truy vấn.

Câu hỏi để mở, chưa cần quyết ngay: FinReflectKG không có năm 2025, nên tập test theo thời gian (nếu muốn) phải là cạnh mới xuất hiện năm 2024 so với 2022–2023.


## 7. Dựng đồ thị (bước 2B.3–2B.4)

**Tái lập** (env `finkg`):
```bash
python scripts/finreflectkg_extract.py      # -> data/finreflectkg_sub/work/candidates.parquet (D8: năm, 18 quan hệ, 11 loại; cờ nguồn và văn mẫu)
python scripts/build_finreflectkg_sub.py --k 2   # -> data/finreflectkg_sub/build/{nodes,edges,alias,unions,filer_alias,generic_removed}.tsv, stats.json
```
Mặc định đã gồm D17 (`--drop-relations introduces`) và D18 (`--regulates-direction authority`); `--drop-relations` (rỗng) `--regulates-direction raw` cho lại đồ thị ứng viên trước D17 (bản đó giữ ở `data/finreflectkg_sub/build_pre_d17/`).
Mã: `src/finhrm/kg/finreflectkg_resolve.py` (chuẩn hóa, đồng nghĩa, viết tắt, trang bìa, tên chung chung), test `tests/test_finreflectkg_resolve.py`.

### 7.1. Từ dòng đến cạnh

| Bước | Dòng / tên / nút |
|---|---|
| Dòng D8 (năm, quan hệ, loại) | 504.895 |
| Cả hai tên có trong đoạn nguồn (tên ≤ 4 ký tự phải khớp nguyên từ) | 319.000 (63,2%) |
| Bỏ đoạn văn mẫu (D14): phụ lục 4.848, biểu đồ hiệu suất/nhóm so sánh 2.435, tiểu sử lãnh đạo 2.219 | 309.479 |
| Tên khác nhau (tên, loại) | 96.075 → 83.729 nút trước khi bỏ tên chung chung |
| D17: bỏ `introduces` (13.335 dòng). D18: `regulates` giữ 2.583 dòng có đầu là cơ quan, đảo 907 dòng chỉ có đuôi là cơ quan, bỏ 755 dòng không có đầu nào là cơ quan | |
| Bỏ tên chung chung (1.772 nút, 31.145 dòng), vòng tự thân (3.242 dòng) | 76.298 nút, 155.569 cạnh |
| **k-core k=2** | **14.526 nút, 84.939 cạnh, 17 quan hệ (16 quan hệ ≥ 300 cạnh), 556 công ty nộp** |

D17/D18 áp ở mức cạnh **sau** bước gộp tên, nên tên, họ và mã nút giống hệt đồ thị ứng viên (mẫu kiểm tra cũ vẫn khớp theo mã nút). Trước D17–D18 (đồ thị ứng viên, commit `9a523d1`): 81.753 nút, 166.218 cạnh trước k-core; 15.029 nút, 88.170 cạnh, 18 quan hệ sau k-core.

### 7.2. Gộp biến thể tên (mọi phép gộp ghi trong `unions.tsv`, mọi tên gốc trong `alias.tsv`)

1. **Khóa chuẩn hóa**: chữ thường, giải `&amp;`, bỏ dấu câu và phần trong ngoặc, `&`→`and`, bỏ `the` đầu, mỗi từ về số ít (`u.s .`→`us`, `cyber-attacks`→`cyberattack`). Khóa công ty bỏ thêm hậu tố pháp lý ở cuối (`inc`, `corp`, `llc`, `n.a.`, `l.p.`, `plc`…) nhưng giữ `bank` (`jpmorgan chase bank, n.a.` là công ty con, không phải JPM).
2. **Họ loại**: loại thực thể của FinReflectKG nhiễu, nên gộp trong bảy họ (công ty, cơ quan, thị trường, địa lý, hàng hóa, sự kiện, ngành). Một tên chỉ gộp sang họ khác khi họ đó chiếm ≥ 2/3 số lần nhắc (3.491 tên); tên có hậu tố pháp lý bị gán ORG_REG/ORG_GOV chuyển về họ công ty (79 tên: ngân hàng, hãng kiểm toán, trừ cơ quan liên bang như FDIC).
3. **Đồng nghĩa viết tay** (92 phép gộp): nhóm hub lớn (`united states`/`us`/`usa`, `sec`/`securities and exchange commission`, `covid-19`/`covid-19 pandemic`, `nyse`, `nasdaq`, `s&p 500 index`, `moody's`, Big Four…) và mã bang Mỹ chỉ trong họ địa lý (`mi`→`michigan`; bỏ các mã trùng từ thường như `in`, `or`, `me`).
4. **Viết tắt có bằng chứng** (275): cặp `Tên đầy đủ (VIẾT TẮT)` trích từ chính các đoạn nguồn; cần ≥ 3 đoạn ủng hộ, ≥ 70% bằng chứng của từ viết tắt trỏ về cùng tên đầy đủ, từ viết tắt hai chữ cần ≥ 20 đoạn.
5. **Công ty nộp** (417): tên pháp lý trang bìa 10-K (mọi năm, gồm tên cũ như `facebook`→META, `coach`→TPR) và tên rút gọn công ty tự định nghĩa (`Meta Platforms, Inc. ("Meta")`); bỏ khóa trỏ tới nhiều mã. **14 mã trùng công ty** gộp làm một: lớp cổ phiếu (GOOGL→GOOG, FOX→FOXA, NWS→NWSA, BRK.B→BRK-B, BF.B→BF-B, UAA→UA) và đổi mã (FISV→FI, WLTW→WTW, PEAK→DOC, HCN→WELL, CHK→EXE, BHI→BKR, LB→BBWI, LUK→JEF); FOX/FOXA, GOOG/GOOGL, NWS/NWSA là cùng một 10-K trích hai lần trong cửa sổ, giữ hai nút sẽ rò rỉ train/test. Đuôi công ty viết bằng chính mã của công ty nộp (`so` trong 10-K của SO; 4.415 dòng) là công ty nộp → vòng tự thân, bị bỏ.
6. **rapidfuzz** (201): tỉ lệ ≥ 94 trên khóa, cùng họ, cùng số; chỉ khi mọi từ khác nhau là biến thể chính tả của từ dài (≥ 4 ký tự), không phải số hiệu (`block iv`/`block v`, `sce trust v`/`vi`, `wifi 6`/`6e` không gộp).

Không ánh xạ chuỗi mã của **công ty khác** dùng như tên (`ge`, `rtx`, `ptc`): `ptc` trong 10-K của BRK-B là production tax credit.

### 7.3. Tên chung chung (mọi họ)

Tiêu chí: tên chỉ "một X nào đó" chứ không chỉ một thực thể xác định: giữ chỗ (`product x`, `supplier a`), từ vai trò (`supplier`, `regulator`, `government`, `hospital`, `broker`), danh từ loại (`product`, `raw material`, `market`), danh từ chức năng áp dụng cho mọi công ty (`supply chain`, `office space`, `it system`, `inventory`), giao dịch không xác định (`acquisition`, `clinical trial`, `settlement`). Giữ loại hàng hóa theo ngành (`steel`, `vaccine`, `pipeline`) và thực thể có tên. Trong họ ngành, từ ngành (`technology`, `energy`) là ngành thật nên giữ. Danh sách đã bỏ kèm số lần nhắc: `generic_removed.tsv` (**người dùng nên duyệt phần đầu danh sách**). Loại sự kiện chung (`natural disaster`, `pandemic`…, 204 nút) được giữ (D13), đánh dấu `event_category`.

### 7.4. Đồ thị kết quả

Sau D17–D18:
- Họ nút: hàng hóa 5.186, công ty 4.735 (556 công ty nộp), địa lý 2.105, sự kiện 1.162, cơ quan 625, ngành 437, thị trường 276.
- Cạnh theo quan hệ: operates_in 22.597, depends_on 16.998, impacted_by 8.524, produces 7.630, partners_with 5.248, subject_to 4.725, has_stake_in 4.000, supplies 3.766, competes_with 2.612, invests_in 2.365, regulates 1.750 (mọi cạnh có đầu là cơ quan), announces 1.294, member_of 1.138, involved_in 1.021, impacts 577, acquires 541, causes_shortage_of 153.
- 93,7% cạnh có một đầu là công ty nộp; 17.822 cạnh công ty–công ty (partners_with 4.609, depends_on 3.918, has_stake_in 2.764, competes_with 2.359, supplies 1.319…), trong đó 2.097 cạnh giữa hai công ty nộp. Nút bậc cao nhất: `united states` 758, WELL 626, `covid-19` 553, `natural disaster` 472, `new york stock exchange` 468.
- Tác động của D17–D18 so với đồ thị ứng viên: −503 nút (chủ yếu họ hàng hóa, do bỏ `introduces`), −3.231 cạnh; `regulates` 2.233 → 1.750. Trong số cạnh `regulates` bị bỏ có khoảng 150 cạnh mà đầu là địa lý (`european union`, `united states`, `japan` → `pfas`, công ty…) và vài cạnh đầu là sàn giao dịch: nhiều cạnh trong số này đúng nghĩa nhưng nằm ngoài quy tắc D18.
- **D26**: `build/regulates_dropped.tsv` liệt kê 1.662 dòng `regulates` bị D18 sửa (907 đảo chiều, 755 bỏ; 618 cặp đầu–đuôi bị bỏ khác nhau), mỗi dòng kèm tên gốc, họ hai đầu, nguồn và đoạn văn; với dòng đảo, cột `edge_in_graph` cho biết cạnh đã đảo có trong đồ thị cuối không (790/907). Dòng bị bỏ theo họ: công ty → công ty 476, địa lý → hàng hóa 120, địa lý → công ty 60, công ty → thị trường 30… Dựng lại vào thư mục tạm để xuất file: `nodes.tsv`, `edges.tsv` (SHA-256 `1e2ee3e0…4113f`), `alias.tsv`, `generic_removed.tsv`, `filer_alias.tsv`, `family_conflicts.tsv` trùng từng byte; `unions.tsv` cùng nội dung nhưng khác thứ tự dòng (thứ tự duyệt `set` của Python). Ghi là hạn chế trong khóa luận.

## 8. Kiểm tra độ chính xác 100 bộ ba (2B.4)

`python scripts/finreflectkg_audit_sample.py --seed <seed> --out <dir> [--exclude <mẫu cũ>]`: lấy cạnh đều từ đồ thị cuối, kèm dòng FinReflectKG gốc và đoạn nguồn; phiếu `audit_sheet.tsv` để điền.

| Mẫu | Vai trò | Nhãn nháp (Claude subagent) | Trạng thái |
|---|---|---|---|
| `audit/dev_seed20261103` (đồ thị trước D14) | **tập phát triển**: đã dùng để tìm lỗi hệ thống | 58 đúng / 19 một phần / 23 sai | không dùng làm ước lượng |
| `audit/test_seed20261104` (đồ thị hiện tại, loại bộ ba của mẫu dev) | **ước lượng chính thức** | 54 đúng / 34 một phần / 12 sai → 0,54 [0,44; 0,63] nếu một phần tính là sai, 0,88 [0,80; 0,93] nếu tính là đúng | **chờ người dùng duyệt** |

Số trên là **nhãn nháp của LLM, chưa phải số chính thức**. Hai mẫu do hai subagent khác nhau chấm; tỉ lệ "một phần" chênh nhau (19 so với 34) có thể một phần do người chấm, nên không so trực tiếp hai mẫu. Mẫu lỗi lặp lại trong mẫu kiểm tra (nháp): `depends_on` yếu nhất (2/16 đúng; chi phí hay việc sử dụng bị ghi thành phụ thuộc), `introduces` 0/4, `regulates` hay bị ngược chiều, quan hệ thương mại bị gán nhãn sai (bên thuê thành `partners_with`), còn đuôi mơ hồ lọt bộ lọc (`digital`, `network infrastructure`). Không thấy lỗi gộp tên trong mẫu kiểm tra. Hệ quả cho khóa luận: kết quả CQA trên FinReflectKG-sub là trên dữ liệu nhiễu đáng kể; báo kèm độ chính xác đã duyệt, và khi phân tích theo quan hệ nên tách các quan hệ tin cậy (`operates_in`, `produces`, `impacted_by`) khỏi quan hệ yếu (`depends_on`, `introduces`).

### 8.1. Tính lại trên mẫu kiểm tra sau D17–D18 (không lấy mẫu mới)

`python scripts/finreflectkg_audit_rescore.py --audit data/finreflectkg_sub/audit/test_seed20261104 --build data/finreflectkg_sub/build --regrade data/finreflectkg_sub/audit/test_seed20261104/regrade_d17_claude.tsv --tag d17` → `rescore_d17.tsv`, `rescore_d17.json` trong thư mục mẫu.

Đồ thị mới là tập con của đồ thị ứng viên (cạnh `regulates` đảo chiều coi là cùng cạnh), nên các dòng của mẫu cũ còn lại trong đồ thị mới vẫn là mẫu đều của đồ thị mới. Xử lý từng dòng:
- 4 dòng `introduces` (id 6, 11, 65, 91): loại (D17).
- 1 dòng `regulates` không có đầu nào là cơ quan (id 86, `fis` → `new york stock exchange`, họ thị trường): loại (D18). Nếu đảo chiều thì dòng này đúng một phần; quy tắc D18 bỏ nó.
- 2 dòng `regulates` bị đảo, **Claude chấm lại theo đoạn nguồn**: id 84 `sec regulates amzn` → đúng (Amazon báo cáo theo "the SEC's rules and forms"; trước là một phần vì ngược chiều); id 76 `national bank of belgium regulates trv` → vẫn một phần (đoạn nguồn nói NBB giám sát Lloyd's Brussels, công ty con của Lloyd's mà Travelers dùng cho khách hàng EU, không phải Travelers).
- Không dòng nào mất do k-core: 95 dòng còn lại đều có trong `build/edges.tsv` mới.

| | n | đúng / một phần / sai | nghiêm (một phần = sai) [Wilson 95%] | nới (một phần = đúng) [Wilson 95%] |
|---|---|---|---|---|
| trước (đồ thị ứng viên) | 100 | 54 / 34 / 12 | 0,54 [0,44; 0,63] | 0,88 [0,80; 0,93] |
| **sau D17–D18** | **95** | **55 / 28 / 12** | **0,58 [0,48; 0,67]** | **0,87 [0,79; 0,93]** |
| `operates_in` | 17 | 13 / 3 / 1 | 0,76 [0,53; 0,90] | 0,94 [0,73; 0,99] |
| `depends_on` | 16 | 2 / 9 / 5 | 0,12 [0,03; 0,36] | 0,69 [0,44; 0,86] |
| `produces` | 16 | 13 / 3 / 0 | 0,81 [0,57; 0,93] | 1,00 [0,81; 1,00] |
| `partners_with` | 10 | 5 / 4 / 1 | 0,50 [0,24; 0,76] | 0,90 [0,60; 0,98] |
| `impacted_by` | 8 | 7 / 1 / 0 | 0,88 [0,53; 0,98] | 1,00 [0,68; 1,00] |
| `subject_to` | 8 | 6 / 1 / 1 | 0,75 [0,41; 0,93] | 0,88 [0,53; 0,98] |
| `has_stake_in` | 5 | 1 / 2 / 2 | 0,20 [0,04; 0,62] | 0,60 [0,23; 0,88] |
| `invests_in` | 4 | 2 / 2 / 0 | 0,50 [0,15; 0,85] | 1,00 [0,51; 1,00] |
| `regulates` | 4 | 2 / 1 / 1 | 0,50 [0,15; 0,85] | 0,75 [0,30; 0,95] |
| `supplies` | 3 | 0 / 2 / 1 | 0,00 [0,00; 0,56] | 0,67 [0,21; 0,94] |
| `competes_with` | 2 | 2 / 0 / 0 | 1,00 [0,34; 1,00] | 1,00 [0,34; 1,00] |
| `acquires`, `impacts` | 1 mỗi loại | 1 / 0 / 0 | | |

Vẫn là **nhãn nháp** (subagent + Claude chấm lại hai dòng) cho tới khi người dùng duyệt. Hai lưu ý: (1) D17–D18 được chọn một phần nhờ chính mẫu này, nên ước lượng sau hơi lạc quan (chênh lệch nhỏ vì chỉ bỏ nguyên một quan hệ và sửa chiều theo quy tắc chung, không sửa từng dòng); (2) ước lượng theo quan hệ có n rất nhỏ, chỉ dùng để thấy xu hướng. Các quan hệ công ty–công ty quan trọng cho truy vấn chuỗi (`has_stake_in`, `supplies`, `partners_with`) có độ chính xác nghiêm thấp trên mẫu nhỏ này; muốn báo riêng cho chúng cần mẫu phân tầng theo quan hệ (chưa làm).

### 8.2. Mẫu kiểm tra phân tầng D22 (đã duyệt 2026-11-08, D82)

`python scripts/finreflectkg_audit_sample.py --stratify company --n-per-stratum 50 50 --seed 20261107 --out data/finreflectkg_sub/audit/strat_seed20261107 --exclude <dev>/audit_sample.jsonl <test>/audit_sample.jsonl`. Tầng `company_company` = cả hai đầu thuộc họ công ty (17.822 cạnh, trọng số 0,210), tầng `other` (67.117 cạnh, 0,790). Loại cạnh của hai mẫu cũ theo cả `triplet_id` lẫn khóa cạnh (cạnh `regulates` tính cả chiều ngược): 175 cạnh của đồ thị bị loại khỏi khung mẫu. Hướng dẫn chấm viết ra lần đầu: `docs/finreflectkg_audit_rubric.md` (định nghĩa từng quan hệ; `depends_on` theo D19); bản v2 (D30, sửa sau khi đã thấy nháp v1) đóng băng tại `c6ec90d` cho lượt duyệt.

**Nhãn.** Một Claude subagent chấm nháp cả 100 dòng (`audit_draft_claude.tsv`, v1), rồi chấm lại 15 dòng theo v2 (`audit_draft_claude_v2.tsv`). Duyệt theo D82: vòng 1 chấm mù (tệp không có nhãn nháp; một công cụ AI khác đề xuất nhãn, người dùng duyệt), đóng băng rồi mới mở nháp; vòng 2 đối chiếu 23 dòng (18 dòng verdict lệch nháp v2, 2 dòng cờ D30 lệch, 6 dòng do một bản nhận xét của công cụ AI nêu), người dùng tự quyết từng dòng. Nhãn cuối: người dùng thực hiện, có sự hỗ trợ của Claude và của một công cụ AI khác. Tệp, nhãn và số đầy đủ: `results/finreflectkg_sub/audit_d22/` (`summary.md`; `python scripts/finreflectkg_audit_d22.py score`, commit `e22cec1`; bootstrap trong tầng B = 10.000, seed 20261108).

| | n | đúng / một phần / sai | nghiêm [Wilson 95%] | nới [Wilson 95%] |
|---|---|---|---|---|
| công ty–công ty | 50 | 17 / 31 / 2 | 0,34 [0,22; 0,48] | 0,96 [0,87; 0,99] |
| còn lại | 50 | 37 / 8 / 5 | 0,74 [0,60; 0,84] | 0,90 [0,79; 0,96] |
| **tổng có trọng số** | 100 | | **0,66** [0,55; 0,75] (bootstrap; Wald [0,56; 0,76]) | **0,91** [0,84; 0,97] (Wald [0,85; 0,98]) |

**Báo ba phần (D83; có trọng số, cộng lại 100%):** đúng hoàn toàn 65,6% (= nghiêm); có quan hệ thật giữa hai thực thể nhưng ghi chưa chuẩn 25,7% (`partial` = nới − nghiêm); không có cơ sở trong đoạn nguồn 8,7% (= 1 − nới, [2,8%; 15,9%]). Cạnh giữa hai công ty: 34% / 62% / 4%; cạnh còn lại: 74% / 16% / 10%.

Theo cách chấm trước D30 (`--pre-d30`: 8 dòng `correct` có `hypothetical = yes` hoặc `supplies_tail_product = yes` thành `partial`): nghiêm 0,53 [0,42; 0,64], nới 0,91. Không có dòng `unclear`. So với các bộ nhãn khác trên cùng 100 cạnh: nháp v2 0,65 / 0,91 (tầng công ty–công ty 0,32); nhãn vòng 1 0,73 / 0,98 (0,56); nháp v1 0,54 / 0,93. Đồng thuận vòng 1 – nháp v2: verdict trùng 0,82 [0,74; 0,89], kappa 0,66 [0,52; 0,79]; đây không phải đồng thuận người – LLM vì nhãn vòng 1 do một công cụ AI khác đề xuất. Mọi lệch đều theo một chiều (vòng 1 nới hơn); ở vòng 2, 17/18 dòng lệch được đổi theo nháp, nên nhãn cuối trùng nháp v2 ở 99/100 dòng (không tách được "nháp đúng" với "neo theo nháp"). Số theo định nghĩa `depends_on` hẹp chỉ có trên nháp v1 (nghiêm 0,53), không tính lại (D82 (c)).

Mẫu lỗi chính (nhãn cuối): ở tầng công ty–công ty, đuôi là tên nhóm chung chứ không phải thực thể ("investment advisor", "technology firm", "startup", "credit union") ở 12/50 cạnh (`tail_too_vague`, `partial` theo cách đọc của người dùng, ghi chú D82 (7)); `partners_with` gắn cho quan hệ tín dụng, kiểm toán, ủy thác trái phiếu, tái bảo hiểm, phái sinh, sở hữu (12/17 cạnh `partners_with` là `relation_mislabeled`); `depends_on` yếu nhất (nghiêm có trọng số 0,14; 4/24 cạnh `incorrect`, đều ở tầng còn lại). `operates_in` (16/16), `impacted_by` (9/9), `produces` (7/7) đúng hết. Bảng theo quan hệ: `summary.md` mục 4 (n nhỏ, chỉ xem xu hướng).

Giới hạn (D82 (f)): D30 sửa hướng dẫn sau khi thấy nháp v1 của chính mẫu này (vì vậy báo kèm số trước D30); n theo quan hệ nhỏ; mỗi cạnh chỉ chấm một dòng nguồn đại diện (35/100 cạnh có hơn một dòng gốc); một người duyệt, nhãn vòng 1 do một công cụ AI khác đề xuất; hướng dẫn không định nghĩa "quá mơ hồ"; khung mẫu loại 175 cạnh của hai mẫu cũ (0,2%). Lưu ý "D17–D18 được chọn một phần nhờ chính mẫu" ở 8.1 thuộc mẫu cũ seed 20261104, không áp cho mẫu này (mẫu D22 rút sau D17–D18, từ đồ thị đã sửa).

## 9. Chia tập và sinh truy vấn (2B.6)

**Tái lập**: `python scripts/gen_queries.py --edges data/finreflectkg_sub/build/edges.tsv --h hn --r rel --t tn --nodes data/finreflectkg_sub/build/nodes.tsv --out data/finreflectkg_sub/v1 --seed 0` (15–28 phút trên laptop). Mã: `src/finhrm/queries/sampler.py`, test `tests/test_sampler.py`. Đầu ra đúng định dạng BetaE, nạp bằng `FinReflectKGSubLogicalQuery` (`src/finhrm/ultra_compat.py`); đã chạy thử UltraQuery fine-tune 20 bước trên bộ này.

- **Chia cạnh 90/5/5 theo cặp nút không thứ tự** (D15): 76.608 / 4.159 / 4.172 cạnh (sau D17–D18; trước đó 79.557 / 4.302 / 4.311); nút nào cũng có cạnh train.
- **Truy vấn** theo BetaE: train 10 loại (`1p` = mọi cặp (đầu, quan hệ) của train; loại EPFO bằng số `1p`; loại phủ định bằng 1/10); valid/test 14 loại + `4p`, `4i` (chỉ cho RQ3). Mọi truy vấn có 1–100 đáp án trên đồ thị đánh giá; valid/test có ít nhất một đáp án khó; phủ định phải làm thay đổi tập đáp án.

| tập | 1p | 2p | 3p | 2i | 3i | ip | pi | 2in | 3in | inp | pin | pni | 2u | up | 4p | 4i |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| train | 38.410 | 38.410 | 38.410 | 38.410 | 38.410 | | | 3.841 | 3.841 | 3.841 | 3.841 | 3.841 | | | | |
| train chỉ qua cạnh công ty–công ty | 11.555 | 4.862 | 4.407 | 8.540 | 7.321 | | | 905 | 619 | 184 | 368 | 291 | | | | |
| valid | 5.476 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 |
| test | 5.547 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 | 5.000 |
| valid chỉ qua cạnh công ty–công ty | 1.068 | 623 | 553 | 735 | 657 | 177 | 290 | 1.014 | 509 | 203 | 453 | 341 | 1.151 | 342 | 343 | 556 |
| test chỉ qua cạnh công ty–công ty | 973 | 615 | 549 | 700 | 626 | 141 | 272 | 1.036 | 485 | 158 | 440 | 309 | 1.206 | 318 | 349 | 508 |
| test số đáp án khó TB | 1,4 | 4,7 | 6,0 | 1,4 | 1,3 | 6,3 | 2,9 | 2,1 | 1,7 | 4,9 | 4,4 | 2,0 | 2,6 | 4,1 | 7,1 | 1,2 |

"Chỉ qua cạnh công ty–công ty": mọi cạnh trong lời giải dùng để sinh truy vấn nối hai nút họ công ty (với `1p`: đầu và mọi đáp án là công ty). Khoảng 10–25% truy vấn mỗi loại ở test; thấp nhất `ip` (141) và `inp` (158); trước D17–D18 là 147 và 177. Đủ để báo riêng một tập con "chuỗi công ty", nhưng nhỏ cho `ip`.

## 10. Kiểm tra độ khó: baseline độ phổ biến và UltraQuery zero-shot (2026-11-03, chưa phải kết quả)

Bảng: `results/sanity/1p_popularity_vs_ultraquery_20261103.csv`. Baseline độ phổ biến (`scripts/popularity_baseline.py`) xếp mọi thực thể theo số lần làm đuôi của quan hệ trong train, **bỏ qua thực thể đầu**; lọc và lấy trung bình theo truy vấn như `evaluate()` của ULTRA.

| `1p` MRR (test) | độ phổ biến | UltraQuery |
|---|---|---|
| FB15k-237 | 0,313 | 0,406 (đã huấn luyện trên FB15k-237) |
| FinDKG v1 | 0,070 | chưa đo |
| FinReflectKG-sub v1 (sau D17–D18) | 0,067 | **0,011** zero-shot (toàn bộ 80.547 truy vấn test; EPFO 0,050, phủ định 0,007) |

- Trên FinReflectKG-sub, UltraQuery zero-shot kém baseline độ phổ biến khoảng 6 lần ở `1p`. Fine-tune 200 bước (job02, đồ thị ứng viên, tập con) và 40 bước (laptop, đồ thị mới, tập con) chưa vượt được; số trên tập con quá nhiễu để kết luận thêm. Fine-tune không phá checkpoint: loss bước đầu cao (1,5–1,6) vì mô hình zero-shot lệch thang trên đồ thị mới, sau đó giảm.
- Bản thân baseline độ phổ biến cũng thấp (0,067 so với 0,313 trên FB15k-237): phần lớn cạnh test không đoán được từ phân bố quan hệ. Giả thuyết (chưa kiểm): đồ thị hình sao quanh công ty nộp, đuôi bậc thấp (k-core 2), chia theo cặp nút nên cạnh test không có cạnh song song hay ngược chiều trong train, và cạnh trích xuất bằng LLM có tính ngẫu nhiên (độ chính xác nghiêm ~0,58).
- Hệ quả: nếu các mô hình huấn luyện đầy đủ vẫn chỉ quanh mức độ phổ biến, khác biệt giữa FinHRM và baseline trên KG chính sẽ chìm trong nhiễu (RQ1, RQ4). Đề xuất: đưa baseline độ phổ biến vào mọi bảng làm mức sàn, và trong job03 chạy trước một lượt huấn luyện đủ dài (UltraQuery fine-tune, GNN-QE) trên FinReflectKG-sub để xem có vượt mức sàn rõ ràng không. Cần người dùng quyết định có coi đây là điều kiện trước khi đóng băng hay dùng FinReflectKG-sub làm KG chính.

### 10.1. Mức sàn D23 và chẩn đoán ULTRA 50g (2026-11-03, chỉ valid)

- **Tách valid (D24)**: `configs/eval/finreflectkg_sub_v1_valid_split.json` (`scripts/make_valid_split.py`, seed 20261106): 300 truy vấn mỗi loại để chọn checkpoint (4.800), còn lại 75.676 để chấm cổng (`1p` 5.176, các loại khác 4.700). File ghi hash của các pickle valid và của thứ tự toàn bộ truy vấn valid; vòng huấn luyện kiểm lại trước khi dùng. FinDKG có file tương tự (`findkg_v1_valid_split.json`).
- **Mức sàn theo phép toán cuối** (`src/finhrm/eval/floor.py`, `scripts/floor_baseline.py`): tính hai đường, NumPy và đưa điểm vào `batch_evaluate`/`evaluate()` của ULTRA như một mô hình; lệch tối đa 1,1e-16 trên RR từng truy vấn. `1p` trên toàn valid: 0,069325 theo cả NumPy lẫn `scripts/popularity_baseline.py` (trùng đến chữ số cuối, cùng cách phá hòa). Bảng: `results/job03a_prep/floor_finreflectkg_sub_v1_valid.csv`, kiểm tra: `floor_finreflectkg_sub_v1_checks.json`.

| Mức sàn, tập chấm cổng | MRR |
|---|---|
| (a) `1p` | **0,0691** → cần MRR mô hình ≥ 0,0891 (chênh ≥ 0,02 vì 25% × 0,069 = 0,017 nhỏ hơn) |
| (b) trung bình `2p 3p 2i 3i ip pi 2u up` | **0,0711** → cần ≥ 0,0911 |
| theo loại: `2p` 0,046, `3p` 0,040, `2i` 0,128, `3i` 0,147, `ip` 0,053, `pi` 0,073, `2u` 0,045, `up` 0,038 | |
| chỉ báo: `2in` 0,036, `3in` 0,111, `inp` 0,051, `pin` 0,031, `pni` 0,031, `4p` 0,037, `4i` 0,150 | |

- **ULTRA `ultra_50g` zero-shot, `1p`, tập chấm cổng** (`scripts/eval_query_model.py`, `ultra_ckpt=ultra_50g.pth`, `qe_ckpt=null`; `results/job03a_prep/ultra50g_zs_1p_gate.json`): **MRR 0,129**, Hits@1/3/10 0,067 / 0,142 / 0,250, gần gấp đôi mức sàn 0,069. So với `ultraquery.pth` zero-shot `1p` 0,011 (test, mục 10). Đây là chẩn đoán, không phải cổng: một mô hình dự đoán liên kết tổng quát không huấn luyện trên đồ thị này đã vượt rõ mức sàn ở `1p`, nên phần lớn `1p` của FinReflectKG-sub học được từ cấu trúc; điểm 0,011 của `ultraquery.pth` là vấn đề của checkpoint UltraQuery (đã huấn luyện tiếp trên truy vấn FB15k-237) chứ không phải dữ liệu. Chưa nói gì về các loại nhiều bước (điều kiện b).
- FinDKG (tham khảo, không có cổng): mức sàn `1p` 0,077, trung bình 8 loại 0,039 trên tập chấm cổng (`floor_findkg_v1_*`).


## 11. Bộ phụ `v1_struct`: nguồn có cấu trúc (D73, 2026-11-06, phiên 17)

**Mục đích:** bằng chứng độc lập cho Chương 3 (ontology) và RQ2; v1 không đổi, hệ thống và demo không dùng bộ phụ. Quyết định và mọi ghi chú (ghi trước): `docs/decisions.md` D73. Lược đồ: `docs/ontology.md`. Nguồn và giấy phép: `docs/data_card.md`.

**Tái lập** (env `finkg`; `FINHRM_HTTP_UA` = tên + email liên hệ):
```bash
python -I scripts/d73_fetch_wikipedia.py      # 4 revision cũ của "List of S&P 500 companies"
python -I scripts/d73_fetch_edgar.py          # CIK -> 10-K trong cửa sổ -> mọi EX-21* (cache, chạy lại được)
python -I scripts/d73_pilot.py                # đếm cổng G-a/G-b, tên EX-21, nối tên (không dựng)
python -I scripts/d73_build.py                # dựng v1_struct (chỉ phần có cổng đạt)
python -I scripts/d73_audit_sample.py         # mẫu kiểm tay 50 cặp (seed 20261109); dự phòng: --seed 20261110 --only tier1_multi --exclude ...
python -I scripts/d73_compat.py --tiers all   # phép đo tương thích (D73 (6)); --tiers tier1_multi cho phương án dự phòng
python -I scripts/ontology_stats.py           # bảng miền xác định / miền giá trị cho docs/ontology.md
```
Mã: `src/finhrm/extract/http_fetch.py` (tải lịch sự, cache, manifest), `src/finhrm/kg/struct_sources.py` (bảng Wikipedia theo tên cột, tách tên EX-21, nối tên), test `tests/test_struct_sources.py`.

### 11.1. Nguồn và cửa sổ

- GICS và sàn: revision Wikipedia **mới nhất trước 2025-01-01** còn liệt kê một mã của công ty nộp (quyết định (f) dưới D73, cho khớp ảnh chụp 2024): revision 2024-12-26 cho 499 công ty, revision cũ hơn 24; 5 công ty vào chỉ số sau 2024 (COIN, DASH, EXE, TKO, WSM) lấy revision hiện tại 2026-11, cờ `label_after_snapshot`. Quy tắc ban đầu của D73 (1) lấy revision mới nhất có mã (hiện tại 466, cũ 62); 13 công ty đổi nhãn (mục 11.3). 15 nhãn GICS trước thay đổi 17/03/2023, giữ nguyên, có cờ. Sàn suy từ template của cột Symbol (NYSE 366, Nasdaq 161, Cboe BZX 1).
- EX-21: 10-K nộp 2022–2025 có kỳ kết thúc ≤ 2024-12-31. Lý do mở tới 2025: nhãn `year` của FinReflectKG không thống nhất là năm nộp (mục 2), nên cửa sổ 2022–2024 của v1 gồm 10-K nộp 2022–2025. CIK = hợp mọi CIK trong 5 revision (pháp nhân kế thừa: XOM, BLK); dự phòng `company_tickers.json` chỉ khi tên khớp (chặn APC → ARKO Petroleum, STI → Solidion).
- 22 mã không có CIK: công ty biến mất trước 2022 nhưng là nút `co:` của v1 vì 10-K khác nhắc tên (bí danh trang bìa mọi năm). Trong 556 nút `co:` có **55 nút không có dòng FinReflectKG nào trong cửa sổ** dưới mã của chính nó.

### 11.2. Pilot và cổng (D73 (7))

| Cổng | Kết quả | Ngưỡng |
|---|---|---|
| G-a: có cả ngành và tiểu ngành GICS | 528/556 = 0,950 (501/501 công ty có dòng trong cửa sổ) | ≥ 0,90 |
| G-a: có sàn | 528/556 = 0,950 | ≥ 0,90 |
| G-b (i): có EX-21 đọc được | 530/556 = 0,953 (497/501) | ≥ 0,85 |
| G-b (ii): cặp `has_subsidiary` nối hai nút v1 | 795 (lượt đếm đầu 804, trước khi bỏ 9 cặp hai nút `co:` cùng CIK) | ≥ 300 |
| G-b (iii): công ty nộp đứng đầu cạnh | 301 | ≥ 100 |

Bảng trên là pilot theo quy tắc revision của D73 (1) (`reports/pilot_results.json`, giữ nguyên). Đếm lại G-a theo quyết định (f) (`d73_pilot.py --gics-only` → `reports/pilot_results_gics_f.json`): vẫn 528/556 cho GICS và sàn, cùng 28 công ty thiếu.

Tên EX-21: 318.866 dòng, 110.246 cặp (công ty nộp, tên) khác nhau, trung vị 71 tên mỗi công ty mỗi năm nộp (trung bình 165, tối đa 3.132); 1,31% cặp tên khớp một nút v1; 4.660 dòng khớp vào chính công ty nộp (bỏ). Cặp theo tầng: bậc 1 nhiều từ 448, bậc 1 một từ 343, bậc 2 (rapidfuzz) 4. Cặp có đuôi là công ty nộp khác: 37 (ví dụ AVGO → Broadcom Corporation, BMY → Celgene, IBM → Red Hat, MSFT → Activision, XOM → Pioneer). Kỳ vọng D73 (9) đo được ở pilot: đạt 8/12.

### 11.3. Đồ thị kết quả

14.669 nút, **86.652 cạnh** = v1 (84.939, mọi split) + 528 `in_gics_sector` + 528 `in_gics_sub_industry` + 129 `sub_industry_of` + 528 `listed_on` (1.713 cạnh mới). 795 cặp `has_subsidiary` **không** vào tập cạnh vì trượt cổng D73 (8) (mục 11.4), chỉ giữ ở `processed/has_subsidiary_candidates.tsv`; trước khi chấm, bản dựng có 87.447 cạnh. 11 ngành, 129 tiểu ngành (mỗi tiểu ngành thuộc đúng một ngành). Độ nhất quán sàn với v1 (chỉ đếm, `mappings/exchange_mapping.tsv`): 339/351 công ty nộp có cạnh v1 tới `market:new york stock exchange` (chủ yếu `member_of`) có `listed_on` NYSE; Nasdaq 147/162. Phép đếm này gộp mọi quan hệ; chỉ tính cạnh `member_of` (cặp công ty nộp–nút sàn, cạnh của `build/edges.tsv`): 478/498 = **0,960** (`results/v1_struct/precheck/precheck.md` mục (d); 27 dòng lệch phân loại nháp ở đó).

**Quyết định (f)** (ghi dưới D73, nhãn lấy từ revision mới nhất trước 2025-01-01): so với bản dựng trước, 13 công ty đổi nhãn (cũ → mới), 14 cạnh đổi đuôi, số nút và số cạnh không đổi, `sub_industry_of` không đổi; mọi file EX-21 và bảng ứng viên trùng từng byte (so `MANIFEST.sha256`). 9 sàn: DPZ, EVRG, KMB, LIN, WMT Nasdaq → NYSE; FI Nasdaq → NYSE (mã cuối 2024 là FI, mã hiện tại FISV); EXPD, FITB, KHC NYSE → Nasdaq. 1 ngành: DD Industrials / Industrial Conglomerates → Materials / Specialty Chemicals. 3 tiểu ngành: GNRC Heavy Electrical Equipment → Electrical Components & Equipment, PLTR và TRMB Application Software → Internet Services & Infrastructure / Electronic Equipment & Instruments. Độ khớp `member_of` 0,954 → 0,960 (mọi quan hệ 0,942 → 0,947): 8 dòng lệch cũ mất, 5 dòng mới ở chiều ngược lại vì v1 có cạnh tới cả hai sàn. Đối chiếu đoạn 10-K của cạnh v1 (nháp của Claude): nhãn mới khớp thời điểm cuối 2024 với DPZ (chuyển sang Nasdaq 02/01/2025) và FI (sang NYSE 07/06/2023), nhưng **sai với EVRG, EXPD, LIN**: 10-K năm 2023–2024 đã ghi sàn mới, revision cuối 2024 của Wikipedia chưa cập nhật (cùng loại với CPB). Kỳ vọng ghi trước "7 công ty, 12 nhãn" lệch so với thực tế "5 công ty, 13 nhãn" vì phép đếm kỳ vọng chỉ dò mã của dòng revision hiện tại (FISV, ILMN), còn quy tắc xét mọi mã của công ty: FI có trong revision cuối 2024 dưới mã FI; ILMN không có trong revision cuối 2024 nhưng có trong revision 2023-12-31 (nhãn không đổi).

### 11.4. Chất lượng `has_subsidiary` (D73 (8)) — **không đạt, bỏ khỏi tập cạnh**

Nhãn cuối do người dùng gán, có sự hỗ trợ của Claude (Claude soạn nháp và tra cứu; người dùng quyết từng dòng, ghi nguồn vào `note`; bản điền mù chỉ mù một phần vì nháp đã được đọc trước). Nhãn `correct`/`incorrect`/`insufficient_info`; điểm bằng `scripts/d73_audit_score.py score`, kết quả `results/v1_struct/audit/score_*.json`, `gate.json`.

| Mẫu | Bậc 1 nhiều từ | Bậc 1 một từ | Bậc 2 | Precision nghiêm có trọng số | Cổng 0,9 |
|---|---|---|---|---|---|
| Mẫu 1 (`sample_seed20261109.csv`) | 20/25 | 10/21 | 1/4 | **0,66** (gộp 31/50, Wilson [0,48; 0,74]) | trượt |
| Mẫu dự phòng (`fallback_tier1multi_seed20261110.csv`) | 41/50 | – | – | **0,82** [0,69; 0,90] | trượt |

- Gộp sau (chỉ để báo, không phải cổng): bậc 1 nhiều từ của hai mẫu 61/75 = 0,81 [0,71; 0,89].
- So với nháp của Claude (0,68 / 0,86): người dùng đổi 4/100 nhãn, đều sang `incorrect` (mẫu 1 dòng 22 Maple Flats; mẫu dự phòng dòng 13 National Lumber, 23 GE HealthCare, 49 Air Wisconsin). Mức khớp 96/100 không phải độ đồng thuận giữa hai người gán độc lập.
- **Kiểm độ nhạy theo tiêu chí** (làm sau khi có nhãn, ghi trước khi chạy; `scripts/d73_sensitivity.py`, `results/v1_struct/audit/sensitivity.md`; cờ nới là nháp của Claude, chờ người dùng xác nhận). Nới cộng dồn trên các dòng `incorrect`: R1 cạnh đúng ngoài đời ở ảnh chụp 2024 → mẫu 1 0,74, dự phòng 0,86; R2 thêm "được liệt kê trong EX-21" (liên doanh, đơn vị không hợp nhất) → 0,79 / 0,88; R3 thêm "đúng tại một thời điểm trong cửa sổ" → 0,79 / 0,90 [0,79; 0,96]. Mẫu dự phòng chỉ chạm 0,90 khi xếp chồng cả ba cách nới, trong đó R3 trái với ảnh chụp 2024 của KG; mẫu 1 trượt ở mọi bước. Kết luận "trượt" không phụ thuộc tiêu chí; con số nằm trong 0,82–0,88 với các cách đọc tương thích với ảnh chụp 2024. Người dùng xác nhận cả 28 dòng cờ (không đổi cờ nào). Biến thể không ghi trước (tính dòng `unclear` National Lumber là đúng, đọc nút là doanh nghiệp như Maple Flats): mẫu dự phòng R1 0,88, R2 0,90, R3 0,92; R2 tính liên doanh vốn chủ là đúng cho quan hệ công ty con nên đổi nghĩa quan hệ, cách đọc giữ định nghĩa là R1 (0,86–0,88 < 0,9).
- **Loại lỗi** (28 dòng `incorrect`, nháp của Claude): `identity` 24 (trùng tên 8, nút là bản sao công ty nộp 4, công ty con theo nước so với nút nhóm 4, holding so với đơn vị vận hành 3, nút không phải tổ chức 2, pháp nhân giữ tên công ty khác 2, mua tài sản 1), `relation` 4 (liên doanh vốn chủ 2, đơn vị không hợp nhất 1, chính công ty nộp 1). Phần lớn lỗi nằm ở bước nối tên và độ phân giải thực thể của v1, không phải ở nội dung EX-21.
- Hệ quả theo D73 (8) và ghi chú (v): bỏ `has_subsidiary` khỏi `edges.tsv`; cặp ứng viên giữ ở `processed/has_subsidiary_candidates.tsv`; ba phép đo dùng EX-21 ở mục 11.5 không báo trong Chương 3; bộ nối không sửa.
- Loại lỗi (nháp, khớp với ghi chú của người dùng): (a) khóa `company_squash` bỏ phần trong ngoặc và hậu tố `holding(s)`, nên công ty con theo quốc gia hoặc công ty holding khớp vào nút của thương hiệu/công ty mẹ ("Chubb (NI) Limited" → Chubb bảo hiểm, "Ford Holdings LLC" → Ford); (b) nút `company:` là bản sao của chính công ty nộp (`company:ups`, `company:fis`); (c) trùng tên ngắn ("Talbot Holdings" của AIG ↔ nhà bán lẻ Talbots); (d) **EX-21 liệt kê cả đơn vị không phải công ty con**: XOM đánh dấu "unconsolidated person" (Caspian Pipeline Consortium), ONEOK và Starbucks liệt kê liên doanh 50%; (e) 5 trường hợp cạnh đúng về thực tế nhưng dòng EX-21 là pháp nhân khác (Pepco Holdings ↔ Pepco), chấm `sai` theo hướng dẫn.
- Parser EX-21 (D73 (8)(ii), `results/v1_struct/parser_recall.md`): 10 tài liệu, 353 tên gold (Claude subagent, mù với đầu ra parser, **chưa người duyệt**): recall vi mô **0,997**, precision 0,949 (phần thừa là tên chính công ty nộp ở tiêu đề và dòng tiêu đề nhóm).

### 11.5. Phép đo tương thích (D73 (6); `results/v1_struct/compat_{all,tier1_multi}.md`; Wilson 95%)

Ba dòng có `has_subsidiary` được đo trên cặp ứng viên trước khi có kết quả kiểm tay; vì nguồn trượt cổng, chúng **không báo trong Chương 3** (ghi chú D73 (v)), chỉ giữ để truy vết.

| Phép đo | Mọi bậc | Bậc 1 nhiều từ |
|---|---|---|
| `acquires(a,b)` → `has_subsidiary(a,b)` (a có EX-21, b họ công ty) | 124/396 = 0,31 [0,27; 0,36] | 52/396 = 0,13 [0,10; 0,17] |
| `has_stake_in(a,b)` → `has_subsidiary(a,b)` | 464/2.554 = 0,18 [0,17; 0,20] | 311/2.554 = 0,12 [0,11; 0,14] |
| `competes_with` giữa hai công ty nộp → cùng ngành GICS | 363/476 = 0,76 [0,72; 0,80] (cặp ngẫu nhiên 0,11) | như bên trái |
| → cùng tiểu ngành GICS | 201/476 = 0,42 [0,38; 0,47] (cặp ngẫu nhiên 0,011; trước quyết định (f) 200/476, 0,012) | như bên trái |
| bắc cầu `has_subsidiary` (giữa là công ty nộp) | 1/24 | 0/11 |

Đọc: cạnh `competes_with` của v1 (trích từ văn bản) phù hợp mạnh với GICS (gấp 7 lần ngẫu nhiên ở cấp ngành, khoảng 37 lần ở cấp tiểu ngành). `has_stake_in` và `acquires` phần lớn **không** được EX-21 xác nhận: phù hợp với việc cổ phần/mua lại không hàm ý công ty con, EX-21 chỉ liệt kê công ty con trọng yếu, và lỗi nối tên; nên không thể đọc 0,18 là độ chính xác của `has_stake_in`. Bắc cầu gần như không khép vì công ty mẹ không liệt kê lại công ty con của công ty con niêm yết (và EX-21 được bỏ công ty con không trọng yếu): đây là tính không đầy đủ, không phải phản ví dụ của luật.

### 11.6. Phát hiện phụ về v1 (không sửa v1)

- Ít nhất 5 công ty có hai nút `co:` vì đổi mã không được gộp (ANTM/ELV, FB/META, NLOK/GEN, PKI/RVTY, ABC/COR; cùng CIK), ngoài 14 mã đã gộp ở mục 7.2.
- 52 nút `company:` là bản sao của một công ty nộp (`company:ameren` ↔ `co:aee`, `company:ups` ↔ `co:ups`), do bí danh trang bìa không phủ tên rút gọn.
- `year` của FinReflectKG không thống nhất (mục 2).
