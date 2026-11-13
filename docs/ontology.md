# Ontology của FinReflectKG-sub (v1 và bộ phụ `v1_struct`)

**Ngày:** 2026-11-06 (phiên 17). **Trạng thái:** mô tả lược đồ đã dựng; quan hệ `has_subsidiary` **không đạt cổng chất lượng D73 (8)** (người dùng gán nhãn cuối, có sự hỗ trợ của Claude (nháp nhãn, tra cứu); precision nghiêm có trọng số 0,66 ở mẫu 1 và 0,82 [0,69; 0,90] ở mẫu dự phòng bậc 1 nhiều từ, đều dưới 0,9) nên **không có trong tập cạnh** của `v1_struct`; 795 cặp ứng viên giữ ở `processed/has_subsidiary_candidates.tsv` cho phân tích (`docs/finreflectkg_sub.md` 11.4).
**Đặc tả máy đọc được:** `configs/data/finreflectkg_sub_ontology.yaml` (phân cấp lớp, định nghĩa và miền dự định của 22 quan hệ, đặc tính, 15 câu hỏi năng lực, ánh xạ FIBO). Tệp OWL: `results/v1_struct/ontology/finreflectkg_sub.ttl`; hình: `results/v1_struct/ontology/schema.{svg,png}`. Các mục 0, 2.1, 3.4, 4 (4.1, 4.2 viết lại theo Chương 3; 4.3), 5.2 (R1–R10, H1–H3), 5.3, 8, 9, 10 là **nháp của Claude, chờ người dùng duyệt** (ghi chú "hoàn thiện ontology" và các ghi chú sửa theo quyết định dưới D73); mục 3.3 (`has_subsidiary`) đã tách nghĩa khỏi tiêu chí bằng chứng theo quyết định của người dùng.
**Số liệu:** sinh lại bằng `python -I scripts/ontology_stats.py` → `results/v1_struct/ontology_stats.{json,md}` (đọc `data/finreflectkg_sub/v1_struct/processed/{edges,nodes}.tsv` và đặc tả).
**Quyết định liên quan:** D8 (bộ lọc FinReflectKG), D13–D18 (gộp tên, bỏ `introduces`, chiều `regulates`), D19/D30 (định nghĩa quan hệ trong hướng dẫn chấm), D59–D61 (luật tầng 1), D73 (nguồn có cấu trúc).

## 0. Mục đích, phạm vi và câu hỏi năng lực

**Mục đích.** Mô tả thực thể và quan hệ có cấu trúc giữa các công ty S&P 500 và môi trường kinh doanh của chúng (đối thủ, đối tác, nhà cung cấp, sản phẩm, địa bàn, cơ quan quản lý, sự kiện), đủ để trả lời truy vấn logic phức (14 loại BetaE, DSL ở `docs/dsl.md`) và để kiểm nhất quán bằng luật. **Người dùng:** bộ suy luận (tầng 1 ký hiệu, tầng 2 B2/FinHRM), bộ phân tích câu hỏi (Qwen3-8B), người đọc khóa luận.

**Phạm vi.** Thực thể có tên nêu trong 10-K có `year` 2022–2024 của FinReflectKG (556 công ty nộp); quan hệ cấu trúc giữa chúng, không tỷ lệ, không mốc thời gian. **Ngoài phạm vi:** số liệu tài chính, giá cổ phiếu, dự báo, khuyến nghị (CLAUDE.md mục 2); con người (D8); phụ thuộc theo tỷ lệ (sở hữu %, khách hàng ≥ 10%).

**Câu hỏi năng lực** (`competency_questions` trong đặc tả; chọn tay: 6 câu theo loại truy vấn hệ thống đang trả lời, 2 câu bộ phụ thêm, 7 câu từ quan hệ và luật của Chương 3 bản thảo (Bảng 3.2, 3.3, ví dụ 3.3.2); số phủ chỉ mô tả danh sách này). Mọi câu DSL qua `dsl.parse` và `dsl.check` (tập tên quan hệ mở rộng để kiểm cú pháp).

| | Câu hỏi | DSL | Loại | Trả lời được ở |
|---|---|---|---|---|
| CQ01 | Intel nêu những đối thủ cạnh tranh nào? | `?Y . competes_with("Intel", Y)` | `1p` | v1 |
| CQ02 | Công ty nào cung cấp cho các đối thủ của Intel? | `?Y . ∃X : competes_with("Intel", X) ∧ supplies(Y, X)` | `2p` | v1 |
| CQ03 | Công ty nào vừa hoạt động ở Đức vừa phụ thuộc vào lithium? | `?Y . operates_in(Y, "Germany") ∧ depends_on(Y, "lithium")` | `2i` | v1 |
| CQ04 | Công ty nào chịu sự quản lý của FERC và chịu tác động của COVID-19? | `?Y . regulates("FERC", Y) ∧ impacted_by(Y, "COVID-19")` | `2i` | v1 |
| CQ05 | Công ty nào chịu tác động của COVID-19 nhưng không hoạt động ở Trung Quốc? | `?Y . impacted_by(Y, "COVID-19") ∧ ¬ operates_in(Y, "China")` | `2in` | v1 |
| CQ06 | Các công ty mà Apple nắm cổ phần sản xuất những gì? | `?Y . ∃X : has_stake_in("Apple", X) ∧ produces(X, Y)` | `2p` | v1 |
| CQ07 | Công ty nào thuộc tiểu ngành GICS Semiconductors và là đối thủ Intel nêu tên? | `?Y . in_gics_sub_industry(Y, "Semiconductors") ∧ competes_with("Intel", Y)` | `2i` | chỉ `v1_struct` |
| CQ08 | Công ty ngành GICS Financials nào niêm yết trên Nasdaq? | `?Y . in_gics_sector(Y, "Financials") ∧ listed_on(Y, "Nasdaq")` | `2i` | chỉ `v1_struct` |
| CQ09 | Berkshire Hathaway có những công ty con nào? | `?Y . has_subsidiary("Berkshire Hathaway", Y)` | `1p` | không (chỉ bảng ứng viên, trượt cổng D73 (8)) |
| CQ10 | Ai là cổ đông lớn (trên 5%) của Apple? | `?Y . major_shareholder_of(Y, "Apple")` | `1p` | không |
| CQ11 | Những công ty con của các nhà cung cấp cho Apple không thuộc tiểu ngành Bán dẫn là công ty nào? (ví dụ `pin`, Chương 3 mục 3.3.2) | `?Y . ∃X : supplies(X, "Apple") ∧ has_subsidiary(X, Y) ∧ ¬ in_gics_sub_industry(Y, "Semiconductors")` | `pin` | không (cần `has_subsidiary`; chỉ bảng ứng viên) |
| CQ12 | Ai là CEO của Apple? | `?Y . ceo_of(Y, "Apple")` | `1p` | không |
| CQ13 | Công ty liên kết của Apple là những công ty nào? | `?Y . affiliate_of(Y, "Apple")` | `1p` | không |
| CQ14 | Khách hàng (là công ty) của Skyworks là những công ty nào? | `?Y . supplies("Skyworks", Y)` | `1p` | v1, **một phần** |
| CQ15 | Tập đoàn nào có công ty con chịu rủi ro lãi suất (luật R9)? | `?Y . ∃X : exposed_to_risk(X, "interest rate risk") ∧ has_subsidiary(Y, X)` | `2p` | không |

CQ11: bản thảo viết `supplier_of(X, Apple)` và `in_sector(Y, Semiconductors)`; ở đây đổi tên theo KG (`supplies`, `in_gics_sub_industry`, vì Semiconductors là tiểu ngành GICS), giữ `has_subsidiary`. Nhãn GICS chỉ có cho công ty nộp, nên với Y là nút `company:` vế phủ định luôn đúng vì thiếu nhãn, không phải vì khác ngành. CQ14: `customer_of(Y, Skyworks)` của Chương 3 chỉ biểu diễn được một phần, bằng `supplies` với đuôi là công ty (Skyworks có 23 cạnh như vậy: Apple, Samsung, Cisco…); phần khác nằm ở `depends_on` (D19). Chọn Skyworks sau khi kiểm `build/edges.tsv`: REIT có nhiều cạnh `supplies` tới công ty hơn nhưng đuôi là người thuê mặt bằng.

Phủ: 7/15 trên v1 (CQ14 một phần), thêm 2 trên `v1_struct` (không vào hệ thống, D73 (0)), 6 không trả lời được (CQ09, CQ11 chỉ có bảng ứng viên `has_subsidiary`). Cả 6 câu thuộc nhóm sở hữu–kiểm soát (CQ09, 10, 11, 13), con người (CQ12) và rủi ro (CQ15) của Chương 3; lý do ở mục 4.2 (b). Đây là khoảng cách chính giữa ontology thiết kế và ontology dựng được từ FinReflectKG.

## 1. Hai tầng của lược đồ

- **v1** (`data/finreflectkg_sub/v1/`): lược đồ **từ dưới lên**. Lấy nhãn quan hệ và loại thực thể của FinReflectKG (LLM trích từ 10-K), chọn 17 quan hệ cấu trúc, gộp 11 loại thực thể thành 7 họ, sửa chiều và gộp biến thể. Miền xác định và miền giá trị của mỗi quan hệ **đọc từ dữ liệu**, không áp từ trước. Đây là KG của hệ thống đầu-cuối, của các bảng RQ1/RQ3/RQ4 và của demo.
- **v1_struct** (`data/finreflectkg_sub/v1_struct/`, D73): v1 **không sửa** + 5 quan hệ từ nguồn có cấu trúc (Wikipedia S&P 500, SEC EDGAR Exhibit 21) với miền xác định/miền giá trị cố định theo nguồn. Chỉ dùng cho chương ontology và RQ2 (phép đo tương thích); không chia tập, không sinh truy vấn, không vào hệ thống.

## 2. Lớp (họ nút)

### 2.1. Phân cấp khái niệm

Mỗi nút thuộc đúng một họ, xác định bởi tiền tố mã (các họ rời nhau theo cách dựng). Phân cấp dưới đây là **khái niệm**: không lưu trong KG, không suy cạnh nào từ nó; dùng để định nghĩa miền dự định (mục 3.4) bằng nhóm `org` = {filer, company} (lớp Company) và `agent` = {filer, company, authority} (lớp Organization).

```
Thing (thực thể)
├── Organization (tổ chức)
│   ├── Company (công ty)                      company:
│   │   └── Filer (công ty nộp 10-K)           co:
│   └── Authority (cơ quan)                    authority:
├── Place (địa lý)                             place:
├── Goods (hàng hóa, dịch vụ)                  goods:
├── Event (sự kiện)                            event:
├── Market (thị trường)                        market:
│   └── Exchange (sàn niêm yết)                exchange:      (v1_struct)
└── Classification (phân ngành)
    ├── FreeSector (ngành tự do)               sector:
    ├── GICSSector (ngành GICS)                gics_sector:   (v1_struct)
    └── GICSSubIndustry (tiểu ngành GICS)      gics_sub_industry: (v1_struct)
```

**Company và Authority tách theo mã nút, không theo nghĩa.** Hai họ `company:` và `authority:` rời nhau trong dữ liệu chỉ vì mỗi nút mang một tiền tố, lấy từ loại thực thể của FinReflectKG (ORG/COMP → `company:`, ORG_REG/ORG_GOV → `authority:`). Về nghĩa chúng không rời nhau: phản ví dụ là hãng xếp hạng tín nhiệm (`authority:a.m. best`) là công ty nhưng nằm trong `authority:` vì FinReflectKG gán ORG_REG. Vì vậy lược đồ chỉ khai Authority ⊑ Organization, **không** khai Company rời Authority (mục 10).

Hai điểm lệch khác giữa khái niệm và dữ liệu: Filer là Company về nghĩa nhưng hai họ tách mã, nên 52 nút `company:` là bản sao của công ty nộp (11.6 của `docs/finreflectkg_sub.md`); Exchange là Market về nghĩa nhưng nút `exchange:` không nối với nút `market:` của v1 (D73 (2)).

### 2.2. Bảng họ nút

| Họ (tiền tố mã nút) | Nút v1 | Nút v1_struct | Loại FinReflectKG gốc | Ví dụ | Ghi chú |
|---|---|---|---|---|---|
| công ty nộp (`co:`) | 556 | 556 | ORG (cột `ticker`) | `co:aapl`, `co:brk-b` | 14 mã trùng công ty đã gộp (`docs/finreflectkg_sub.md` 7.2); 55 nút không có 10-K trong cửa sổ dưới mã của mình (`docs/finreflectkg_sub.md` 11.1) |
| công ty khác (`company:`) | 4.179 | 4.179 | ORG, COMP | `company:instagram`, `company:jpmorgan chase bank` | tên bỏ hậu tố pháp lý (giữ `bank`); 52 nút là bản sao của một công ty nộp (11.6) |
| cơ quan (`authority:`) | 625 | 625 | ORG_REG, ORG_GOV | `authority:sec`, `authority:a.m. best` | hãng xếp hạng nằm ở đây vì FinReflectKG gán ORG_REG |
| thị trường (`market:`) | 276 | 276 | FIN_MARKET | `market:new york stock exchange`, `market:s&p 500 index` | trộn sàn, chỉ số và thị trường |
| địa lý (`place:`) | 2.105 | 2.105 | GPE | `place:united states` | mã bang Mỹ gộp về tên đầy đủ |
| hàng hóa (`goods:`) | 5.186 | 5.186 | PRODUCT, RAW_MATERIAL, LOGISTICS | `goods:lithium`, `goods:vaccine` | |
| sự kiện (`event:`) | 1.162 | 1.162 | EVENT | `event:covid-19` | 204 nút loại sự kiện chung được giữ, có cờ (D13) |
| ngành tự do (`sector:`) | 437 | 437 | SECTOR | `sector:semiconductor` | nhãn tự do do LLM trích, **không** phải GICS |
| ngành GICS (`gics_sector:`) | – | 11 | – (Wikipedia) | `gics_sector:information technology` | |
| tiểu ngành GICS (`gics_sub_industry:`) | – | 129 | – (Wikipedia) | `gics_sub_industry:semiconductors` | 15 công ty mang nhãn GICS trước 17/03/2023 |
| sàn (`exchange:`) | – | 3 | – (Wikipedia) | `exchange:nyse`, `exchange:nasdaq`, `exchange:cboe bzx` | ánh xạ tham chiếu sang `market:` của v1, không gộp |
| **Tổng** | **14.526** | **14.669** | | | |

Loại FinReflectKG **không** dùng (D8): PERSON (nút lá, chức danh chung như `ceo`, tên bịa như `john doe`), FIN_INST, CONCEPT, ECON_IND, ACCOUNTING_POLICY, RISK_FACTOR, LITIGATION, SEGMENT, FIN_METRIC, ESG_TOPIC, MACRO_CONDITION, REGULATORY_REQUIREMENT, COMMENTARY (bình luận hoặc chỉ số, không phải thực thể có tên). Bảng ánh xạ loại → họ: `TYPE_FAMILY` trong `src/finhrm/kg/finreflectkg_resolve.py`.

## 3. Quan hệ

### 3.1. Ánh xạ từ nhãn FinReflectKG (v1)

- Giữ 15/29 quan hệ của lược đồ FinReflectKG: `has_stake_in, supplies, depends_on, partners_with, invests_in, produces, operates_in, member_of, regulates, involved_in, impacted_by, causes_shortage_of, subject_to, impacts, announces`; thêm 2 quan hệ ngoài lược đồ nhưng có cấu trúc: `competes_with`, `acquires` (D8).
- Biến thể lemma gộp về tên chuẩn (`supply` → `supplies`, `have_stake_in` → `has_stake_in`, `compete_with` → `competes_with`; `relation_alias_map()` trong `src/finhrm/kg/finreflectkg.py`).
- `regulates` chỉ giữ khi đầu là cơ quan; dòng chỉ có đuôi là cơ quan được đảo chiều (D18).
- Bỏ: `discloses`, `negatively_impacts`, `positively_impacts`, `related_to`, `increases`, `decreases`, `affects_stock`, `stock_decline_due_to`, `stock_rise_due_to`, `market_reacts_to`, `faces`, `guides_on`, `complies_with` (bình luận, chỉ số tài chính hoặc giá cổ phiếu, không phải quan hệ cấu trúc giữa thực thể có tên; `docs/finreflectkg_sub.md` mục 4) và `introduces` (D17: mẫu kiểm 0/12 đúng nghiêm; gần như luôn là "công ty có/mở rộng sản phẩm", không phải ra mắt sản phẩm mới).

### 3.2. Bảng quan hệ

Miền xác định / miền giá trị = các họ chiếm ≥ 1% số cạnh của quan hệ (`filer` = công ty nộp). Cạnh v1 tính trên mọi split; quan hệ v1 có thêm nghịch đảo khi sinh truy vấn (34 kể cả nghịch đảo).

| Quan hệ | Nguồn | Cạnh | train / valid / test (v1) | Miền xác định | Miền giá trị | Đầu / đuôi khác nhau |
|---|---|---|---|---|---|---|
| `acquires` | FinReflectKG (ngoài lược đồ) | 541 | 495 / 23 / 23 | filer 0,96; company 0,04 | company 0,72; goods 0,20; filer 0,05; place 0,02 | 282 / 503 |
| `announces` | FinReflectKG | 1.294 | 1.162 / 57 / 75 | filer 0,88; authority 0,08; company 0,03; place 0,01 | event 0,72; goods 0,17; company 0,07; market 0,02 | 483 / 735 |
| `causes_shortage_of` | FinReflectKG | 153 | 140 / 7 / 6 | filer 0,44; event 0,39; goods 0,07; authority 0,04; company 0,04; place 0,03 | goods 0,95; event 0,05 | 104 / 111 |
| `competes_with` | FinReflectKG (ngoài lược đồ) | 2.612 | 2.353 / 123 / 136 | filer 0,98; goods 0,01 | company 0,69; filer 0,21; goods 0,08 | 377 / 1.396 |
| `depends_on` | FinReflectKG | 16.998 | 15.322 / 830 / 846 | filer 0,97; company 0,01 | goods 0,56; company 0,21; authority 0,07; place 0,07; market 0,03; sector 0,03; filer 0,02; event 0,02 | 804 / 6.387 |
| `has_stake_in` | FinReflectKG | 4.000 | 3.598 / 198 / 204 | filer 0,93; company 0,06 | company 0,64; goods 0,21; filer 0,06; place 0,05; sector 0,02; authority 0,01 | 666 / 3.010 |
| `impacted_by` | FinReflectKG | 8.524 | 7.684 / 436 / 404 | filer 0,99 | event 0,86; goods 0,06; place 0,02; company 0,02; market 0,01; sector 0,01; authority 0,01 | 572 / 1.583 |
| `impacts` | FinReflectKG | 577 | 525 / 25 / 27 | filer 0,72; authority 0,15; event 0,05; goods 0,03; place 0,03 | event 0,35; goods 0,24; sector 0,12; place 0,09; company 0,07; filer 0,06; market 0,05; authority 0,02 | 311 / 464 |
| `invests_in` | FinReflectKG | 2.365 | 2.144 / 114 / 107 | filer 0,98; company 0,01 | goods 0,46; company 0,31; place 0,10; sector 0,06; filer 0,03; market 0,01; event 0,01 | 469 / 1.632 |
| `involved_in` | FinReflectKG | 1.021 | 939 / 46 / 36 | filer 0,89; company 0,07; authority 0,02; place 0,01 | company 0,46; event 0,41; filer 0,07; goods 0,03; authority 0,02 | 436 / 766 |
| `member_of` | FinReflectKG | 1.138 | 1.032 / 53 / 53 | filer 0,94; company 0,05 | market 0,81; company 0,09; authority 0,09 | 545 / 213 |
| `operates_in` | FinReflectKG | 22.597 | 20.343 / 1.112 / 1.142 | filer 0,93; company 0,06 | place 0,87; sector 0,06; goods 0,05 | 1.285 / 3.399 |
| `partners_with` | FinReflectKG | 5.248 | 4.742 / 280 / 226 | filer 0,97; company 0,03 | company 0,75; filer 0,13; authority 0,07; goods 0,03 | 627 / 2.656 |
| `produces` | FinReflectKG | 7.630 | 6.901 / 357 / 372 | filer 0,90; company 0,08 | goods 0,96; company 0,02 | 923 / 3.539 |
| `regulates` | FinReflectKG (chiều sửa, D18) | 1.750 | 1.567 / 87 / 96 | authority 1,00 | filer 0,53; company 0,21; goods 0,16; authority 0,03; event 0,02; market 0,02; place 0,02; sector 0,01 | 373 / 870 |
| `subject_to` | FinReflectKG | 4.725 | 4.255 / 229 / 241 | filer 0,95; company 0,04 | authority 0,70; company 0,08; place 0,08; event 0,07; market 0,04; goods 0,01 | 651 / 1.129 |
| `supplies` | FinReflectKG | 3.766 | 3.406 / 182 / 178 | filer 0,86; company 0,11; goods 0,01 | goods 0,59; company 0,30; filer 0,05; authority 0,03; place 0,02 | 806 / 2.346 |
| `in_gics_sector` | Wikipedia (v1_struct) | 528 | – | filer 1,00 | gics_sector 1,00 | 528 / 11 |
| `in_gics_sub_industry` | Wikipedia (v1_struct) | 528 | – | filer 1,00 | gics_sub_industry 1,00 | 528 / 129 |
| `sub_industry_of` | Wikipedia (v1_struct) | 129 | – | gics_sub_industry 1,00 | gics_sector 1,00 | 129 / 11 |
| `listed_on` | Wikipedia (v1_struct; suy từ template cột Symbol) | 528 | – | filer 1,00 | exchange 1,00 | 528 / 3 |
| `has_subsidiary` (ứng viên, **không trong tập cạnh**) | SEC EDGAR Exhibit 21 — trượt cổng D73 (8), precision 0,82 ở bậc 1 nhiều từ | 0 (795 cặp ứng viên) | – | filer 1,00 | company 0,95; filer 0,05 | 301 / 745 (ứng viên) |

Quan sát: 93,7% cạnh v1 có một đầu là công ty nộp (đồ thị gần như hai phía, `docs/finreflectkg_sub.md` 5.1); miền giá trị của `depends_on`, `impacted_by`, `regulates`, `subject_to` trải trên 6–8 họ vì loại thực thể của FinReflectKG nhiễu; `operates_in`, `produces`, `causes_shortage_of`, `competes_with` có miền giá trị chặt.

### 3.3. Ngữ nghĩa các quan hệ mới (D73)

- `in_gics_sector(c, s)`, `in_gics_sub_industry(c, i)`: phân ngành GICS của công ty nộp c theo bảng "List of S&P 500 companies" ở **revision mới nhất trước 2025-01-01** còn liệt kê một mã của c (quyết định (f) dưới D73, cho khớp ảnh chụp 2024; oldid ghi trong `gics.tsv`). 5 công ty vào chỉ số sau 2024 (COIN, DASH, EXE, TKO, WSM) không có trong các revision đó nên lấy revision hiện tại (2026-11), gắn cờ `label_after_snapshot = true`. Chỉ công ty nộp có nhãn; nút `company:` không có.
- `sub_industry_of(i, s)`: tiểu ngành i thuộc ngành s, lấy từ đồng xuất hiện trong bảng (mỗi tiểu ngành thuộc đúng một ngành). Không có cấp Industry Group / Industry vì nguồn không có.
- `listed_on(c, x)`: sàn của c **suy ra** từ template của cột Symbol (`NyseSymbol`, `NasdaqSymbol`, `BZX link`), không phải một trường sàn độc lập; lấy cùng revision với nhãn GICS (quy tắc như trên). Công ty đổi sàn trong cửa sổ có thể sai, và Wikipedia có thể chậm: CPB, EVRG, EXPD, LIN đã đổi sàn theo 10-K năm 2023–2024 nhưng revision cuối 2024 vẫn ghi sàn cũ (mục 7).
- `has_subsidiary(a, b)` (**không đạt cổng, chỉ còn bảng ứng viên**).
  - **Định nghĩa** (chỉ phần nghĩa): b là công ty con hợp nhất, trực tiếp hoặc gián tiếp, của a.
  - **Tiêu chí bằng chứng**: một dòng Exhibit 21 ("Subsidiaries of the registrant", Reg S-K Item 601(b)(21)) trong một 10-K do a nộp trong cửa sổ D73 (nộp 2022–2025, kỳ kết thúc ≤ 2024-12-31), nối được vào nút b của v1. Một cặp được chấm theo **tiêu chí D73 (8)(b), nguyên văn** (nhãn đổi thành `correct` / `incorrect` / `insufficient_info` theo ghi chú D73 (8)(i), nghĩa không đổi): "`dung` khi ít nhất một dòng EX-21 của cặp gọi tên **chính tổ chức mà nút b chỉ** trong ngữ cảnh 10-K của v1 (cho phép khác hậu tố pháp lý, dấu câu, viết hoa); `sai` khi nút b chỉ tổ chức khác (trùng tên, nhầm thương hiệu/công ty mẹ, ví dụ "Chubb (NI) Limited" ↔ Chubb bảo hiểm, công ty con theo quốc gia "X (China) Co." ↔ nút công ty X) hoặc dòng không phải tên công ty con; `khong_du_thong_tin` khi không quyết được từ dòng EX-21 và ngữ cảnh." Quy tắc kiến thức ngoài (được dùng, phải ghi nguồn) là bổ sung hậu kỳ, ghi chú D73 (8)(ii). Tiêu chí và mọi nhãn đã gán không đổi; chỉ cách trình bày tách nghĩa khỏi bằng chứng.
  - Ứng viên được sinh khi tên trong EX-21 nối được vào nút b của v1; bước nối này là nơi phát sinh phần lớn lỗi. Công ty con trực tiếp hoặc gián tiếp (EX-21 không phân cấp), không có tỷ lệ; vắng mặt không có nghĩa là không phải công ty con (được bỏ công ty con không trọng yếu). **Lưu ý (phát hiện khi kiểm tay):** EX-21 của một số công ty liệt kê cả đơn vị không phải công ty con, có hoặc không có đánh dấu (XOM: "unconsolidated person"; liên doanh 50% của ONEOK, Starbucks). Vì vậy về mặt dữ liệu, quan hệ này gần với "được liệt kê trong EX-21" hơn là "công ty con" thuần. **Kết quả kiểm tay** (D73 (8), 100 cặp): lỗi chia hai loại có nguyên nhân khác nhau. (i) **Danh tính**: nút v1 ở mức thương hiệu/nhóm hoặc là bản sao của công ty nộp, nên công ty con theo nước hay công ty holding khớp nhầm ("Ford Holdings LLC" → nút Ford, "HarperCollins (UK)" → HarperCollins, "Pepco Holdings" → Pepco); trùng tên (Talbot, Summit, EPIC, United); pháp nhân giữ tên công ty khác sau khi tách/mua. (ii) **Quan hệ**: dòng EX-21 đúng danh tính nhưng không phải công ty con (liên doanh hạch toán theo vốn chủ, đơn vị không hợp nhất, chính công ty nộp ở đầu danh sách). Nguyên nhân (i) là độ phân giải thực thể của v1 cộng bộ nối bỏ phần trong ngoặc và hậu tố `holding(s)`; theo D73 (v) bộ nối không được sửa sau khi thấy mẫu kiểm.

### 3.4. Định nghĩa, miền dự định, đặc tính và độ tuân thủ

Định nghĩa của 17 quan hệ v1 lấy từ hướng dẫn chấm (`docs/finreflectkg_audit_rubric.md`, D19/D30) và bảng DSL (`docs/dsl.md`); `r(a, b)` đọc "a … b". Miền dự định theo **nghĩa**, chỉ ràng buộc họ mà định nghĩa nêu (`*` = mở, không tính); `org` = {filer, company} (lớp Company), `agent` = org ∪ {authority} (lớp Organization). Miền dự định viết **sau** khi đã thấy tỉ lệ ở 3.2, nên độ tuân thủ chỉ để mô tả (ghi chú "hoàn thiện ontology" dưới D73; kỳ vọng ghi trước đều khớp). Cột tuân thủ: tỉ lệ cạnh có đầu / đuôi / cả hai thuộc miền dự định (mọi split v1).

| Quan hệ | Định nghĩa | Miền xác định | Miền giá trị | Đặc tính | Tuân thủ đầu / đuôi / cả hai |
|---|---|---|---|---|---|
| `acquires` | a mua (đã mua hoặc đã ký thỏa thuận mua) b hoặc tài sản/mảng của b | org | org, goods | | 1,00 / 0,97 / 0,97 |
| `announces` | a công bố b (sản phẩm, giao dịch, chương trình, kết quả, kế hoạch) | agent | event, goods | | 0,98 / 0,89 / 0,88 |
| `causes_shortage_of` | a (sự kiện, yếu tố) gây thiếu hụt b | * | goods | | mở / 0,95 / 0,95 |
| `competes_with` | a cạnh tranh với b (đối thủ được nêu tên) | org | org | đối xứng về nghĩa | 0,99 / 0,903 / 0,903 |
| `depends_on` | a dùng hoặc phụ thuộc vào b (nhà cung cấp, đầu vào, công nghệ, hạ tầng, khách hàng lớn; D19) | org | org, goods, authority | | 0,98 / 0,86 / 0,85 |
| `has_stake_in` | a sở hữu vốn hoặc lợi ích sở hữu trong b; không tỷ lệ | org | org | **không** bắc cầu | 0,99 / 0,69 / 0,69 |
| `impacted_by` | a chịu tác động của b (sự kiện, rủi ro, yếu tố; gồm rủi ro giả định, D30) | * | * | | mở |
| `impacts` | a tác động tới b | * | * | trong dữ liệu không phải nghịch đảo của `impacted_by` (PCA 0,001); D91 gộp ở mức M2 theo nghĩa của tên (mục 10) | mở |
| `invests_in` | a bỏ vốn vào b (dự án, khu vực, công nghệ, công ty) | org | org, goods, place | | 0,99 / 0,903 / 0,898 |
| `involved_in` | a là một bên trong b (vụ kiện, sự kiện, chương trình, giao dịch) | agent | event | | 0,98 / 0,41 / 0,40 |
| `member_of` | a là thành viên của b (chỉ số, hiệp hội, tập đoàn, mạng lưới) | org | market, org, authority | | 1,00 / 1,00 / 0,99 |
| `operates_in` | a có hoạt động tại địa điểm, thị trường hoặc ngành b | org | place, market, sector | | 0,99 / 0,94 / 0,93 |
| `partners_with` | a hợp tác, liên minh, liên doanh với b (không gồm mua bán, thuê thuần túy) | org | agent | đối xứng về nghĩa | 0,99 / 0,95 / 0,95 |
| `produces` | a sản xuất, phát triển hoặc cung cấp b như sản phẩm của mình | org | goods | | 0,98 / 0,96 / 0,95 |
| `regulates` | a (cơ quan) quản lý, giám sát, cấp phép cho b (chiều sửa, D18) | authority | * | | 1,00 / mở / 1,00 |
| `subject_to` | a chịu sự điều chỉnh của b (cơ quan; luật, thuế không có họ nút) | org | authority | | 0,99 / 0,70 / 0,70 |
| `supplies` | a cung cấp hàng hóa, dịch vụ cho b, hoặc b là sản phẩm a cung cấp (D30) | org | org, goods | | 0,97 / 0,94 / 0,92 |
| `in_gics_sector` | ngành GICS của công ty nộp a | filer | gics_sector | hàm | 1,00 (theo cách dựng) |
| `in_gics_sub_industry` | tiểu ngành GICS của công ty nộp a | filer | gics_sub_industry | hàm | 1,00 |
| `sub_industry_of` | tiểu ngành a thuộc ngành b | gics_sub_industry | gics_sector | hàm | 1,00 |
| `listed_on` | a niêm yết trên sàn b (suy từ template) | filer | exchange | hàm trong dữ liệu, không hàm trong thực tế (niêm yết kép FDS, VZ) | 1,00 |
| `has_subsidiary` (ứng viên) | b là công ty con hợp nhất, trực tiếp hoặc gián tiếp, của a (tiêu chí bằng chứng EX-21 ở 3.3) | filer | org | bắc cầu về nghĩa | không trong tập cạnh |

**Đọc.** Miền xác định gần như luôn đúng (≥ 0,97) vì 93,7% cạnh có đầu là công ty nộp. Lệch nằm ở miền giá trị, do nhiễu loại thực thể hoặc nhãn quan hệ của FinReflectKG: `involved_in` 0,41 (46% đuôi là công ty), `has_stake_in` 0,69 (21% đuôi là hàng hóa), `subject_to` 0,70 (đuôi rải trên `company`, `place`, `event`, `market`). Giải thích **chưa kiểm từng dòng** (giả thuyết): đuôi công ty của `involved_in` là bên kia của giao dịch hay liên doanh; đuôi hàng hóa của `has_stake_in` là dự án hay tài sản; luật và thuế không có họ nút nên `subject_to` rơi vào họ khác. Đây là đo trên nhãn họ, không phải độ chính xác cạnh (mục 9).

**Đối xứng** (`competes_with`, `partners_with` đúng là quan hệ đối xứng nhưng v1 lưu có hướng theo người kể): cạnh ngược có cho 0,04 / 0,02 số cặp; trên cặp mà cả hai đầu là công ty nộp (chỉ khi đó cạnh ngược mới có thể được trích): 0,18 (n = 552) / 0,09 (n = 646). Cạnh ngược **không** được sinh tự động: luật đối xứng chỉ ở tập (b) để báo (mục 5.1). **Nghịch đảo:** mọi quan hệ có nghịch đảo `r⁻¹` khi sinh truy vấn và trong DSL (34 quan hệ có hướng).

## 4. Đối chiếu với thiết kế từ trên xuống (Chương 3)

Thiết kế so sánh là Chương 3 bản thảo khóa luận: Bảng 3.1 (lớp), Bảng 3.2 (quan hệ), Bảng 3.3 (luật), ví dụ 3.3.2. Đối chiếu theo bản thảo `Khoa_luan_tot_nghiep_HRM_cong_thuc_toan.docx` ở gốc repo (sửa lần cuối 2026-11-05, sha256 `2cbde779cba0a4fe874d44c5e91e34bb001b2000f965d03e9ba1cb2fa1b2fe4f`; người dùng xác nhận đây là bản đã dùng; Claude chỉ tính sha256, không mở nội dung). Người dùng, có sự hỗ trợ của một trợ lý khác, đọc bản thảo và chép vào chat: R1–R10 của Bảng 3.3 và ví dụ 3.3.2 nguyên văn, danh sách quan hệ của Bảng 3.2, danh sách lớp của Bảng 3.1; **Claude không mở file** (ghi chú "bước 4, đối chiếu Chương 3" dưới D73). Thiết kế cũ của đề cương (`docs/plan.md` 2A.1, CLAUDE.md mục 8) chỉ còn ở bảng 4.2 (d). Bảng 3.2 ở đây đã cộng nhóm "Đầu tư" với `invests_in` (Company → Company, Product, Region), người dùng quyết thêm ngày 2026-11-06 nhưng file .docx có sha256 trên chưa có dòng này. Khi Chương 3 sửa, mục này cập nhật theo.

### 4.1. Lớp

| Lớp Chương 3 (Bảng 3.1) | Trong KG | Ghi chú |
|---|---|---|
| Company | Filer (`co:`) + Company (`company:`) | "niêm yết" chỉ là công ty nộp S&P 500; `company:` gồm công ty niêm yết ngoài S&P 500, công ty tư nhân, thương hiệu |
| Person | không có | bỏ ở D8 (nút lá, chức danh chung, tên bịa) |
| Sector (theo GICS) | GICSSector (`gics_sector:`), GICSSubIndustry (`gics_sub_industry:`); chỉ `v1_struct` | hai cấp Sector và Sub-Industry (nguồn không có Industry Group, Industry); chỉ công ty nộp có nhãn |
| Product | Goods (`goods:`) | gồm cả dịch vụ, nguyên liệu, công nghệ |
| Event | Event (`event:`) | |
| Region | Place (`place:`) | trộn quốc gia, bang, thành phố, khu vực; không phân cấp địa lý |
| RegulatoryBody | Authority (`authority:`) | gồm cả hãng xếp hạng vì FinReflectKG gán ORG_REG (2.1) |
| Exchange (Bảng 3.2 dùng, Bảng 3.1 chưa có) | Exchange (`exchange:`, 3 nút, `v1_struct`) | không gộp với `market:` của v1 |
| RiskFactor (Bảng 3.2 dùng, Bảng 3.1 chưa có) | không có | RISK_FACTOR bỏ ở D8 (bình luận, không phải thực thể có tên) |
| (không có ở Chương 3) | Market (`market:`), FreeSector (`sector:`) | lớp từ dưới lên: `market:` trộn sàn, chỉ số, thị trường; `sector:` là nhãn ngành tự do |

Lớp chỉ có ở đề cương: Auditor, Bank (nếu được nêu thì là nút `company:`), Province (Chương 3 thay bằng Region), Sector theo ICB (Chương 3 thay bằng GICS).

### 4.2. Quan hệ

Mức khớp gán theo **định nghĩa** (trường `chapter3` của đặc tả), sau khi đã biết số cạnh từng quan hệ, nên chỉ mô tả; số cạnh do `ontology_stats.py` tính (`results/v1_struct/ontology_stats.md`, mục "Khớp với Bảng 3.2"). Bảng 3.2 chỉ ghi miền → miền giá trị; theo chiều đó `regulated_by(X, Y)` = X chịu sự quản lý của Y, `acquired(A, B)` = A mua B.

**(a) Chương 3 có, KG có**

| Chương 3 | KG | Mức khớp | Cạnh | Ghi chú |
|---|---|---|---|---|
| `operates_in` | `operates_in` | đủ | 22.597 | |
| `produces` | `produces` | đủ | 7.630 | |
| `partner_of` | `partners_with` | đủ | 5.248 | |
| `has_stake_in` | `has_stake_in` | đủ | 4.000 | KG không có tỷ lệ (Chương 3: "kèm tỷ lệ nếu có"); khớp theo định nghĩa, nhưng dữ liệu chỉ 0,69 cạnh có đuôi thuộc miền dự định (21% đuôi là hàng hóa, 3.4) |
| `competitor_of` | `competes_with` | đủ | 2.612 | |
| `involved_in` | `involved_in` | đủ | 1.021 | khớp theo định nghĩa (Chương 3: Company → Event), nhưng dữ liệu chỉ 0,41 đuôi là sự kiện, 0,46 là công ty (3.4) |
| `acquired` | `acquires` | đủ | 541 | |
| `invests_in` (nhóm Đầu tư) | `invests_in` | đủ | 2.365 | bỏ vốn vào dự án, khu vực, công nghệ hoặc công ty, không hàm ý sở hữu; dữ liệu tuân thủ 0,898 (3.4) |
| `in_sector` | `in_gics_sector`, `in_gics_sub_industry` | đủ | 528 + 528 (`v1_struct`) | Chương 3 dùng một quan hệ cho mọi cấp; chỉ công ty nộp |
| `sub_sector_of` | `sub_industry_of` | đủ | 129 (`v1_struct`) | |
| `listed_on` | `listed_on` | đủ | 528 (`v1_struct`) | suy từ template Wikipedia (3.3); một phần nữa ở `member_of` tới nút sàn của v1 |
| `supplier_of` | `supplies` | một phần | 3.766 | chỉ khi đuôi là công ty; đuôi là sản phẩm (D30) không có |
| `customer_of` | `supplies⁻¹`, `depends_on` | một phần | (nằm trong 3.766 và 16.998) | không lưu riêng: `supplies(a, b)` với b là công ty, `depends_on(a, b)` với b là khách hàng lớn (D19) |
| `regulated_by` | `regulates⁻¹`, `subject_to` | một phần | 1.750 + 4.725 | `regulates` khi đuôi là công ty; `subject_to` khi đuôi là cơ quan (luật, thuế không có) |

`depends_on` (16.998 cạnh) khớp một phần với `supplier_of⁻¹` / `customer_of⁻¹` khi đuôi là công ty; `member_of` (1.138) khớp một phần với `listed_on` khi đuôi là sàn.

**(b) Chương 3 có, KG không có**

| Chương 3 | Lý do |
|---|---|
| `has_subsidiary` | chỉ bảng ứng viên từ EX-21; nối tên EX-21 vào nút v1 chỉ đạt precision 0,82 ở tập con tốt nhất, dưới cổng 0,9 (D73 (8), mục 3.3) |
| `affiliate_of` | không có nguồn có cấu trúc riêng; EX-21 trộn liên doanh với công ty con và chỉ một số công ty đánh dấu; `has_stake_in` phủ một phần nhưng không phân biệt và không có tỷ lệ cho R2 |
| `major_shareholder_of` | cần ngưỡng (R3; ở Mỹ là trên 5% theo Section 13(d)) mà FinReflectKG không trích tỷ lệ; bảng sở hữu của 10-K (Item 12) thường chỉ dẫn chiếu sang proxy statement (DEF 14A), nên FinReflectKG (chỉ 10-K) gần như không thể có; phía Person bỏ ở D8 |
| `ceo_of`, `cfo_of`, `board_member_of` | PERSON bỏ ở D8 (nút lá, chức danh chung, tên bịa); ban điều hành bỏ khỏi D73 (người dùng, phiên 16) |
| `exposed_to_risk` | RiskFactor bỏ ở D8; `impacted_by` gần nhưng khác nghĩa (đuôi chủ yếu là sự kiện, 3.2), không tính là phủ |

**(c) KG có, Chương 3 không có**

| KG | Cạnh v1 | Ghi chú |
|---|---|---|
| `impacted_by` | 8.524 | gần `exposed_to_risk` nhưng khác nghĩa |
| `announces` | 1.294 | |
| `impacts` | 577 | |
| `causes_shortage_of` | 153 | |
| phần ngoài điều kiện của 5 quan hệ khớp một phần | – | `depends_on`, `supplies` với đuôi là hàng hóa, công nghệ, hạ tầng; `subject_to` với đuôi là luật, thuế; `regulates` với đuôi không phải công ty; `member_of` với đuôi là chỉ số, hiệp hội |

Cạnh v1 (84.939, mọi split) theo mức khớp **theo định nghĩa** (không phải độ tuân thủ của dữ liệu, 3.4): **đủ 46.014 (0,542), một phần 28.377 (0,334), không 10.548 (0,124)**. Tám quan hệ v1 không trùng tên với quan hệ nào của Bảng 3.2 (4 quan hệ ở (c) cùng `depends_on`, `subject_to`, `regulates`, `member_of`) chiếm 35.159 cạnh (0,414). Theo định nghĩa, Bảng 3.2 phủ trọn khoảng một nửa số cạnh của KG mà hệ thống chạy trên đó; số cạnh thật sự đúng miền thấp hơn, vì một số quan hệ khớp đủ có độ tuân thủ thấp (`involved_in` 0,41, `has_stake_in` 0,69); nhóm kinh doanh (phụ thuộc, tác động, công bố) gần như vắng trong Bảng 3.2.

**(d) Chỉ có ở đề cương** (`docs/plan.md` 2A.1, CLAUDE.md mục 8; không có ở Chương 3)

| Đề cương | Trạng thái | Lý do |
|---|---|---|
| `subsidiary_of` | Chương 3 thay bằng `has_subsidiary` (đảo chiều) | xem (b) |
| `associate_of` | Chương 3 đổi tên thành `affiliate_of` | xem (b) |
| `owns_stake_{5,20,50,100}` | Chương 3 thay bằng `has_stake_in` kèm tỷ lệ và R1–R3 | KG không có tỷ lệ; tỷ lệ sở hữu gián tiếp là tích, không bắc cầu (CLAUDE.md mục 8) |
| `controls` | bỏ | theo thiết kế suy từ quan hệ công ty con (**không** từ tỷ lệ > 50%, CLAUDE.md mục 8); không còn nguồn đạt cổng |
| `in_group` | bỏ | suy được từ cùng công ty mẹ trong EX-21, nhưng nguồn trượt cổng |
| `major_supplier_of`, `major_customer_of` (≥ 10%) | thay bằng `supplies`, `depends_on` | ngưỡng 10% nằm trong thuyết minh khách hàng lớn, FinReflectKG không trích riêng |
| `chairman_of` | bỏ | như nhân sự ở (b) |
| `audited_by` | bỏ | không có trong 29 quan hệ FinReflectKG; có thể lấy từ báo cáo kiểm toán trong 10-K nhưng ngoài phạm vi D73 |
| `borrows_from` | bỏ | không có trong lược đồ FinReflectKG; loại FIN_INST bỏ ở D8 |
| `headquartered_in` | bỏ khỏi D73 | ngoài phạm vi, cần chuẩn hóa địa danh |
| luật `group_exposed_to`, `supply_risk` | không kiểm được | cần `borrows_from`, `major_supplier_of`, `in_group` |

### 4.3. Ánh xạ sang FIBO

FIBO (Financial Industry Business Ontology, EDM Council), bản `master_2026Q3` (thẻ GitHub, 2026-10-20). Mọi IRI đọc từ tệp RDF của bản phát hành hoặc API viewer chính thức (một agent tra, Claude kiểm lại các IRI chính trên tệp gốc). FIBO nay dùng OMG Commons (`cmns-*`) cho tổ chức, địa điểm, cơ quan quản lý, bộ phân loại. Ghi trong đặc tả (`fibo_alignment`) và trong tệp OWL bằng thuộc tính ánh xạ SKOS, **không** dùng `owl:equivalentClass` hay `rdfs:subPropertyOf`: nhiều lớp FIBO là **vai trò** (Supplier, Shareholder, Subsidiary, RegulatoryAgency), khai báo tương đương sẽ khiến suy luận gán vai trò cho mọi công ty.

| Của ta | FIBO | Mức khớp | Ghi chú |
|---|---|---|---|
| Company | `cmns-org:LegalEntity` | gần | FIBO hơi rộng hơn; `fibo-be-le-cb:Corporation` hẹp hơn |
| Filer | `fibo-be-le-cb:PubliclyHeldCompany` | gần | Filer còn yêu cầu nộp 10-K, thuộc S&P 500 |
| Authority | `cmns-rga:RegulatoryAgency` | gần | FIBO là vai trò; hãng xếp hạng gần `fibo-fbc-dae-crt:CreditRatingAgency` (Provisional) |
| Place | `cmns-loc:GeopoliticalEntity` | gần | |
| Goods | `fibo-fnd-pas-pas:Product` | gần | dịch vụ là `cmns-org:Service` |
| Event | `fibo-fnd-dt-oc:Occurrence` | FIBO rộng hơn | |
| Exchange | `fibo-fbc-fct-mkt:Exchange` | đúng | |
| Market | – | không có | FIBO không có lớp thị trường chung; chỉ số là `fibo-ind-mkt-bas:EquityIndex` |
| Classification | `fibo-fnd-arr-cls:IndustrySectorClassifier` | gần | |
| GICSSector, GICSSubIndustry | `fibo-sec-sec-cls:GlobalIndustryClassificationStandardsClassifier` | FIBO rộng hơn | một lớp cho cả bốn cấp GICS, không có cá thể mã GICS |
| `has_stake_in` | `fibo-fbc-fi-fi:holdsSharesIn` | gần | FIBO đi từ vai trò Shareholder tới Issuer; tỷ lệ nằm ở mẫu n-ngôi `EntityOwnership` |
| `has_subsidiary` (ứng viên) | `fibo-be-oac-cctl:hasSubsidiary` | gần | **FIBO định nghĩa theo sở hữu ≥ 50%**; ta theo danh sách công ty con hợp nhất (EX-21), có thể dưới 50% (CLAUDE.md mục 8) |
| `regulates` | `cmns-rga:regulates` | đúng | |
| `member_of` | `cmns-col:isMemberOf` | FIBO rộng hơn | thành viên chỉ số trong FIBO đi qua chứng khoán |
| `listed_on` | `fibo-sec-sec-lst:isTradedOn` | liên quan | FIBO: chứng khoán niêm yết → sàn; đường đi công ty ← `isIssuedBy` – chứng khoán – `isTradedOn` → sàn |
| `in_gics_sector`, `in_gics_sub_industry` | `cmns-cls:isClassifiedBy` | FIBO rộng hơn | |
| `operates_in` | `cmns-loc:hasLocation` | FIBO rộng hơn | |
| `supplies` | `fibo-fnd-pas-pas:supplies` | liên quan | FIBO: nhà cung cấp → sản phẩm; ta gồm cả nhà cung cấp → khách hàng |
| `produces` | `fibo-fnd-rel-rel:produces` | gần | |
| `involved_in` | nghịch đảo của `fibo-fnd-rel-rel:involves` | gần (nghịch đảo) | SKOS không biểu diễn nghịch đảo, chỉ ghi ở đây |
| `acquires`, `depends_on`, `competes_with`, `partners_with`, `announces`, `impacted_by`, `impacts`, `causes_shortage_of` | – | không có | FIBO chỉ có lớp sự kiện `MergerAcquisition`, không có quan hệ bên mua → bên bị mua |

**Đọc.** FIBO phủ tốt các lớp và quan hệ **pháp lý–sở hữu–niêm yết–quản lý** (đúng nhóm mà KG của ta thiếu, mục 0) nhưng không phủ các quan hệ **kinh doanh** trích từ văn bản (cạnh tranh, phụ thuộc, hợp tác, tác động), vốn là phần lớn cạnh của v1. Hai ontology bổ sung cho nhau: ánh xạ cho thấy KG đặt được vào chuẩn ngành ở phần chung, còn phần riêng là đóng góp từ dữ liệu 10-K.

## 5. Luật

### 5.1. Luật của hệ thống (tầng 1, v1; D59–D61, `docs/system.md` mục 3)

| Luật | Dạng | PCA (train) | Kiểm tay 60 cạnh suy ra (D60, nghiêm trên thân đúng) |
|---|---|---|---|
| H1 `regulated_subject` | `regulates(Y, X) → subject_to(X, Y)`, X công ty, Y cơ quan | 0,66 | 1,00 |
| H2 `acquire_stake` | `acquires(X, Y) → has_stake_in(X, Y)`, X, Y công ty | 0,64 | 0,88 |
| H3 `invest_stake` | `invests_in(X, Y) → has_stake_in(X, Y)`, X, Y công ty | 0,61 | 0,40 |

Tập (b) chỉ để báo thêm 3 luật đúng theo nghĩa quan hệ: `partners_sym`, `competes_sym` (đối xứng), `subject_regulates` (nghịch đảo). 9 luật ứng viên còn lại của `rules.CANDIDATES` (bắc cầu `has_stake_in`, rủi ro nguồn cung, kế thừa sản phẩm/địa bàn khi mua lại…) có PCA ≤ 0,41 nên không vào hệ thống. Luật chỉ dùng ở tầng 1 (D61). Ba luật này không có trong Bảng 3.3 của bản thảo; người dùng sẽ thêm thành H1–H3 (mục 5.2; Phụ lục B của bản thảo đã dùng R11–R17 cho luật thiết kế bổ sung, nên luật hệ thống đánh số H).

### 5.2. Đối chiếu với luật Chương 3 (Bảng 3.3, R1–R10 và H1–H3)

R1–R10 ghi nguyên văn Bảng 3.3 theo lời người dùng; H1–H3 là ba luật hệ thống (D59, mục 5.1) người dùng sẽ thêm vào Bảng 3.3 với loại "Dữ liệu (PCA ≥ 0,5)": chọn từ 15 luật ứng viên viết tay (`rules.CANDIDATES`, `docs/system.md` 3.1) bằng PCA (độ đo của AMIE) ≥ 0,5 và support ≥ 50 trên train, **không** phải khai phá tự động. Đánh số H vì Phụ lục B của bản thảo đã dùng R11–R17; luật thiết kế đánh số R, luật chọn từ dữ liệu đánh số H. Cột nhận xét do Claude viết, người dùng đồng ý (ghi chú D73 "bước 4"); cập nhật khi Chương 3 sửa.

| | Luật (Bảng 3.3) | Loại, cơ sở (Chương 3) | Trên KG | Nhận xét |
|---|---|---|---|---|
| R1 | `has_stake_in(A, B, t) ∧ t > 50% → has_subsidiary(A, B)` | Định nghĩa; ASC 810 | không áp được (không có tỷ lệ, không có `has_subsidiary`) | **ngưỡng giả định, không phải định nghĩa**: ASC 810-10-15-8 gọi đa số quyền biểu quyết là "usual condition" của kiểm soát; ngưỡng tính theo quyền biểu quyết, không theo vốn; phản ví dụ FPT sở hữu 45,66% FTEL vẫn là công ty con (ghi chú "Thực tế" của Chương 3) |
| R2 | `has_stake_in(A, B, t) ∧ 20% ≤ t ≤ 50% → affiliate_of(B, A)` | Định nghĩa; ASC 323 | không áp được | **ngưỡng giả định**: ASC 323-10-15-8 gọi 20% là "presumption" có thể bác bỏ; với FPT–FTEL luật sinh `affiliate_of(FTEL, FPT)` sai |
| R3 | `has_stake_in(X, B, t) ∧ t ≥ 5% → major_shareholder_of(X, B)` | Định nghĩa; Schedule 13D/13G | không áp được | Mỹ (Section 13(d)): **trên** 5% một loại cổ phiếu có quyền biểu quyết (> 5%); Việt Nam (Luật Chứng khoán 2019): từ 5% trở lên (≥ 5%) |
| R4 | `has_subsidiary(A, B) ∧ has_subsidiary(B, C) → has_subsidiary(A, C)` | Cấu trúc; kiểm soát bắc cầu | không kiểm được | đúng theo nghĩa (`has_subsidiary` gồm trực tiếp và gián tiếp; `owl:TransitiveProperty`, mục 10); số khép đo trên ứng viên không báo vì nguồn trượt cổng (ghi chú D73 (v)) |
| R5 | `has_subsidiary(A, B) → ¬ competitor_of(A, B)` | Cấu trúc | không kiểm được | đầu là phủ định nên là **ràng buộc** (`has_subsidiary ∧ competitor_of → ⊥`): phát hiện vi phạm, không sinh cạnh, không suy diễn tiến được; công ty con niêm yết riêng vẫn có thể cạnh tranh một phần nên hợp làm luật mềm hơn |
| R6 | `supplier_of(A, B) ↔ customer_of(B, A)` | Cấu trúc; nghịch đảo | đúng theo nghĩa; KG không lưu `customer_of` | chỉ biểu diễn một phần: `supplies` với đuôi là công ty (4.2 (a)) |
| R7 | `competitor_of(A, B) → competitor_of(B, A)` | Cấu trúc; đối xứng | đúng theo nghĩa; cạnh ngược có ở 0,18 cặp nộp–nộp (n = 552) | 0,18 là mức dữ liệu đóng dưới R7, **không** phải độ đúng của luật; hệ thống không sinh cạnh ngược (D59 (b) chỉ báo) |
| R8 | `sub_sector_of(S1, S2) ∧ in_sector(A, S1) → in_sector(A, S2)` | Cấu trúc; phân cấp GICS | 528/528 (`v1_struct`, theo cách dựng) | KG tách `in_gics_sub_industry` / `in_gics_sector`; chỉ minh họa, không vào hệ thống |
| R9 | `has_subsidiary(A, B) ∧ exposed_to_risk(B, K) → exposed_to_risk(A, K)` | Mềm | không kiểm được | thiếu cả `has_subsidiary` và `exposed_to_risk` (CQ15) |
| R10 | `competitor_of(A, B) → ∃S: in_sector(A, S) ∧ in_sector(B, S)` | Mềm | cùng ngành GICS 0,76 [0,72; 0,80], n = 476 cặp nộp–nộp (cặp ngẫu nhiên 0,11); cùng tiểu ngành 0,42 [0,38; 0,47] (0,011) | phép đo tương thích (D73 (6)); đầu có lượng từ tồn tại nên không phải luật Horn |
| H1 | `regulates(Y, X) → subject_to(X, Y)` (`regulated_subject`; X công ty, Y cơ quan) | Dữ liệu (PCA ≥ 0,5) | PCA 0,66 (support 584); kiểm tay 1,00 (11/11) | viết bằng tên Chương 3 thành `regulated_by(X, Y) → regulated_by(X, Y)`: gộp hai nhãn bề mặt của FinReflectKG cho cùng một nghĩa, **không** phải suy luận miền |
| H2 | `acquires(X, Y) → has_stake_in(X, Y)` (`acquire_stake`; X, Y công ty) | Dữ liệu (PCA ≥ 0,5) | PCA 0,64 (support 225); kiểm tay 0,88 (14/16) | ràng buộc loại là cần thiết: 20% đuôi của `acquires` là hàng hóa (mua một dòng sản phẩm không phải nắm cổ phần); cạnh sinh ra không có tỷ lệ nên R1–R3 không áp lên chúng |
| H3 | `invests_in(X, Y) → has_stake_in(X, Y)` (`invest_stake`; X, Y công ty) | Dữ liệu (PCA ≥ 0,5) | PCA 0,61 (support 427); kiểm tay **0,40** (4/10) | `invests_in` ở nhóm "Đầu tư" của Bảng 3.2, không hàm ý sở hữu: phần lớn "invests in" trong 10-K là trái phiếu, phí cấp phép, R&D (D60); giữ như D59 ghi trước, báo thẳng 0,40 |

Kiểm tay H1–H3: 60 cạnh suy ra, người dùng duyệt (D60, `docs/system.md` 3.5): độ chính xác nghiêm trên cạnh có thân đúng như bảng; chung 0,78 [0,63; 0,89] (29/37, gộp không trọng số qua ba luật, mục 9); thân sai 0,38.

**Mâu thuẫn với hệ thống** (cần ghi ở Chương 3). Bản thảo ghi R1–R8 dùng suy diễn tiến, luật mềm chỉ làm hàm phạt. Trong hệ thống: chỉ H1–H3 được suy diễn tiến, chỉ ở tầng 1 (D59, D61), dù độ đúng không chắc chắn (1,00 / 0,88 / 0,40); R7 chỉ được báo (D59 (b)); R8 đúng theo cách dựng ở `v1_struct`, không vào hệ thống; R1–R5, R9 không áp được vì thiếu tỷ lệ, `has_subsidiary`, `exposed_to_risk`; **không có hàm phạt nào** vì `L_rule` đã bỏ (D56–D58), nên luật mềm chỉ còn phép đo R10. Trong ba luật hệ thống, H1 thực chất là gộp nhãn; chỉ H2, H3 là suy luận miền.

Ba phép đo dùng `has_subsidiary` (bắc cầu R4 khép 1/24, `acquires → has_subsidiary` 0,31, `has_stake_in → has_subsidiary` 0,18) đo trên cặp ứng viên trước khi có kết quả kiểm tay; vì nguồn trượt cổng, chúng **không báo trong Chương 3** (ghi chú D73 (v)), chỉ giữ ở `results/v1_struct/compat_{all,tier1_multi}.md` để truy vết. Bắc cầu khép thấp vì EX-21 của công ty mẹ không liệt kê lại công ty con của công ty con niêm yết và được bỏ công ty con không trọng yếu: tính không đầy đủ của nguồn, không phải phản ví dụ. Không luật nào ở đây dùng để sửa v1.

### 5.3. Tiên đề của lược đồ

| Tiên đề | Dạng | Trạng thái |
|---|---|---|
| Họ nút rời nhau | mỗi nút đúng một họ | **áp khi dựng** (tiền tố mã); lệch về nghĩa: bản sao `company:` của công ty nộp, hãng xếp hạng trong `authority:` (2.1) |
| Lớp rời nhau | Organization, Place, Goods, Event, Market, Classification đôi một rời; ba lớp phân ngành rời | khai trong OWL (mục 10); Company và Authority **không** khai rời (tách theo mã, không theo nghĩa, 2.1) |
| Miền xác định / miền giá trị | `r(a, b) → a ∈ D_r ∧ b ∈ R_r` | **chỉ ghi và đo**, không áp (3.4); áp sẽ xóa cạnh đúng bị gán loại sai |
| Tính hàm | `in_gics_sector`, `in_gics_sub_industry`, `sub_industry_of`, `listed_on`: mỗi đầu ≤ 1 đuôi | **áp khi dựng** (một dòng Wikipedia mỗi công ty); `listed_on` không hàm trong thực tế |
| Nhất quán GICS | `in_gics_sub_industry(c, i) ∧ sub_industry_of(i, s) → in_gics_sector(c, s)` | đúng 528/528 theo cách dựng (5.2) |
| Đối xứng | `competes_with(a, b) ↔ competes_with(b, a)`, như vậy với `partners_with` | **không** sinh cạnh; đo ở 3.4 |
| Nghịch đảo | `r⁻¹(a, b) ≡ r(b, a)` | dùng khi sinh truy vấn và trong DSL |
| Không bắc cầu | `has_stake_in` | ghi theo nghĩa (tỷ lệ gián tiếp là tích); luật bắc cầu `has_stake_in` có PCA ≤ 0,41, không vào hệ thống (5.1) |
| Luật miền | `regulated_subject`, `acquire_stake`, `invest_stake` | suy diễn tiến ở tầng 1 (5.1) |

## 6. Giấy phép và trích dẫn

| Nguồn | Phần dùng | Giấy phép / điều kiện | Trích dẫn |
|---|---|---|---|
| FinReflectKG (HF `domyn/FinReflectKG`, revision `81819dfb`) | toàn bộ v1 | CC BY-NC 4.0: phi thương mại, ghi nguồn | Arun et al. 2025, "FinReflectKG: Agentic Construction and Evaluation of Financial Knowledge Graphs", arXiv:2508.17906 |
| Wikipedia "List of S&P 500 companies" | GICS, sàn, CIK | văn bản CC BY-SA 4.0 | kèm oldid `1383776342`, `1265285344`, `1192789360`, `1130173030`, `1062834329` |
| SEC EDGAR (submissions API, filing index, tài liệu `EX-21*`) | bảng ứng viên `has_subsidiary` (không trong KG) | hồ sơ công khai do SEC phát hành; tuân thủ chính sách truy cập (User-Agent có liên hệ, ≤ 10 request/giây) | accession của từng cặp trong `has_subsidiary_candidates.tsv` |
| GICS® | tên ngành, tiểu ngành | nhãn hiệu của MSCI Inc. và S&P Global; chỉ dùng nhãn công khai trên Wikipedia | ghi chú nhãn hiệu trong khóa luận |

## 7. Hạn chế

- v1: loại thực thể nhiễu (miền giá trị trải nhiều họ, 3.4), đồ thị hai phía quanh công ty nộp, độ chính xác cạnh ước lượng 0,66 nghiêm / 0,91 nới theo hướng dẫn v2, 0,53 / 0,91 theo cách chấm trước D30 (mẫu D22, đã duyệt theo D82); một số công ty có hai nút (đổi mã, bản sao `company:`); nhãn `year` của FinReflectKG không thống nhất.
- Gộp nhiều năm không mốc thời gian: v1 gộp 10-K có `year` 2022–2024 của FinReflectKG (nộp 2022–2025, kỳ kết thúc 2021–2024) thành một cạnh, bộ phụ gộp hồ sơ nộp 2022–2025 (91/795 cặp ứng viên không có trong hồ sơ nộp 2024–2025; 4 cặp đuôi là công ty nộp đã tách trước cuối 2024).
- Sàn: khớp với cạnh `member_of` của v1 **0,960** (478/498 cặp công ty nộp–sàn; quy tắc cũ lấy revision hiện tại cho 0,954). 27 dòng lệch với cạnh v1 tới nút sàn (`results/v1_struct/precheck/`, phân loại nháp của Claude, chưa người duyệt): 7 cạnh v1 không phải quan hệ niêm yết, 4 câu lịch sử, 4 chuyển sàn trong cửa sổ, 4 Wikipedia chậm (CPB, EVRG, EXPD, LIN: 10-K 2023–2024 đã ghi sàn mới, revision cuối 2024 chưa), 3 chứng khoán khác, 2 niêm yết kép, 2 lỗi trích xuất v1, 1 chuyển sàn sau 2024 (DPZ, từ 02/01/2025). So với quy tắc cũ, quyết định (f) đổi 9 nhãn sàn: 6 nhãn mới khớp cạnh v1 tại thời điểm cuối 2024 (DPZ chuyển sàn 02/01/2025, FI tháng 6/2023; FITB, KHC, KMB, WMT không có cạnh v1 tới sàn kia), 3 nhãn mới lệch cạnh v1 2023–2024 vì Wikipedia chậm (EVRG, EXPD, LIN).
- v1_struct: GICS và sàn chỉ có cho công ty nộp, lấy từ revision mới nhất trước 2025-01-01 (không theo năm; 5 công ty vào chỉ số sau 2024 dùng revision 2026-11, cờ `label_after_snapshot`); `has_subsidiary` (đã bỏ) phụ thuộc chất lượng nối tên (khóa bỏ phần trong ngoặc và hậu tố `holding(s)`) và gồm cả một số đơn vị không phải công ty con; tên EX-21 không khớp (98,7% cặp) không có trong KG mà chỉ ở `ex21_names.tsv`.

## 8. Thời gian, nguồn gốc, định danh

**Thời gian.** Cạnh v1 nghĩa là "được nêu trong ít nhất một 10-K có `year` 2022–2024" (cột `years` của `build/edges.tsv`; số cặp cạnh–năm 43.016 / 45.589 / 44.560), không phải khoảng hiệu lực; v1 không lưu ngày bắt đầu/kết thúc. Nhãn GICS và sàn là trạng thái tại một revision Wikipedia (499/528 công ty tại 2024-12-26). Toàn bộ KG coi như ảnh chụp 2024 gần đúng: quan hệ đã kết thúc trong cửa sổ vẫn có thể còn trong v1.

**Nguồn gốc.** Mỗi cạnh v1 (`data/finreflectkg_sub/build/edges.tsv`) giữ: số dòng FinReflectKG gộp (`rows`), số công ty nộp kể ra (`filers`), các năm, một `triplet_id` đại diện cùng `source_file`, `page_id`, `chunk_id` (truy về `chunk_text` của parquet gốc; tầng 1 dùng để hiện đoạn 10-K), số dòng bị đảo chiều (`flipped_rows`, D18). Cạnh `v1_struct` (`processed/edges.tsv`): `source = wikipedia`, `provenance` gồm oldid, `gics_version`, cờ `label_after_snapshot`, `inferred_from_template` cho sàn. Ứng viên `has_subsidiary`: accession và dòng EX-21 gốc.

**Định danh.** Mã nút `<họ>:<tên chuẩn hóa>`: `co:` + mã chứng khoán viết thường, `.` → `-` (`co:brk-b`); `company:` tên viết thường, đã lemmatize, bỏ hậu tố pháp lý (giữ `bank`); `place:` đổi mã bang Mỹ sang tên đầy đủ; GICS là nhãn Wikipedia viết thường (`gics_sub_industry:semiconductors`); sàn `exchange:nyse`, `exchange:nasdaq`, `exchange:cboe bzx`. Tên hiển thị của công ty nộp: `data/finreflectkg_sub/names/co_display.tsv` (Wikipedia). Quan hệ: động từ dạng snake_case, đọc từ đầu sang đuôi; hướng ghi `+r` (đọc từ đầu) / `-r` (đọc từ đuôi) trong mã chấm và vết, `r⁻¹` trong DSL.

## 9. Đánh giá ontology

| Tiêu chí | Phép đo | Kết quả | Nguồn |
|---|---|---|---|
| Phủ yêu cầu | 15 câu hỏi năng lực (chọn tay) | 7 trả lời được trên v1 (1 một phần), thêm 2 trên `v1_struct`, 6 không | mục 0 |
| Khớp với Chương 3 | cạnh v1 theo mức khớp **theo định nghĩa** của quan hệ với Bảng 3.2 (theo bản thảo hiện tại) | đủ 0,542, một phần 0,334, không 0,124 | 4.2 |
| Tuân thủ lược đồ | tỉ lệ cạnh có cả hai đầu thuộc miền dự định | ≥ 0,90 ở 9/15 quan hệ v1 có ràng buộc (`competes_with` 0,903 ngay trên, `invests_in` 0,898 ngay dưới); thấp nhất `involved_in` 0,40, `has_stake_in` 0,69, `subject_to` 0,70 | 3.4 |
| Độ chính xác cạnh v1 | mẫu phân tầng 100 cạnh, nghiêm / nới | 0,66 / 0,91 (v2), 0,53 / 0,91 (trước D30); đã duyệt | `docs/finreflectkg_sub.md` 8.2, D30, D82 |
| Nhất quán với nguồn ngoài | `competes_with` giữa hai công ty nộp cùng ngành / tiểu ngành GICS | 0,76 (cặp ngẫu nhiên 0,11) / 0,42 (0,011) | 5.2 |
| | `member_of` tới nút sàn khớp `listed_on` | 0,960 (478/498) | 7 |
| Quan hệ từ nguồn có cấu trúc | precision `has_subsidiary` (nhãn người dùng) | 0,66 / 0,82, trượt cổng 0,9, bỏ | 3.3 |
| Luật miền | 60 cạnh suy ra (20 mỗi luật), kiểm tay (người dùng duyệt) | 0,78 [0,63; 0,89] = 29/37 cạnh có thân đúng, gộp **không trọng số** qua ba luật (Wilson 95%); mỗi luật góp theo số cạnh có thân đúng trong mẫu (11 / 16 / 10), không theo số cạnh luật sinh ra, nên đây không phải ước lượng độ chính xác của toàn bộ cạnh suy ra; từng luật 1,00 / 0,88 / 0,40 | 5.1, 5.2, `docs/system.md` 3.5, `results/rq2/rule_audit/summary.md` |
| Đối xứng | cạnh ngược trên cặp nộp–nộp | `competes_with` 0,18, `partners_with` 0,09 | 3.4 |

**Hình lược đồ** (Chương 3): `results/v1_struct/ontology/schema.svg` (vector) và `schema.png` (2800×1920), sinh bằng `python -I scripts/ontology_figure.py --png` từ đặc tả và `edges.tsv`. Ô = lớp (kèm số nút); mũi tên = quan hệ, gom theo cặp lớp; nét liền là v1, nét đứt xanh là `v1_struct`. Phía mở của đặc tả (`causes_shortage_of`, `impacted_by`, `impacts`, `regulates`, đánh dấu `*`) vẽ theo cặp họ chiếm ≥ 10% số cạnh quan sát của quan hệ. 8 quan hệ Company → Company ghi trong ô Company; `has_subsidiary` ghi chú là ứng viên, không vẽ mũi tên. PNG dựng bằng Chrome chế độ headless (biến `CHROME` nếu không ở đường dẫn mặc định).

**Kết luận (nháp).** Ontology dựng được là ontology **từ dưới lên**: mạnh ở quan hệ kinh doanh (cạnh tranh, cung ứng, phụ thuộc, sản phẩm, địa bàn, quản lý), miền xác định chặt, miền giá trị nhiễu ở một số quan hệ. Nhóm sở hữu–kiểm soát, con người và rủi ro của Chương 3 (cùng kiểm toán, tín dụng của đề cương) **không** dựng được: FinReflectKG không trích, và nguồn có cấu trúc duy nhất thử được (EX-21) trượt cổng vì bước nối tên. Nguồn có cấu trúc chỉ bổ sung được phân ngành và sàn, ở bộ phụ, không vào hệ thống. Theo chiều ngược lại, 12% cạnh v1 (tác động, công bố, thiếu hụt) không có chỗ trong Bảng 3.2 và 33% chỉ khớp một phần (4.2). Trong luật Bảng 3.3, phần lớn không áp hoặc không kiểm được trên KG; ba luật hệ thống thực sự dùng (H1–H3) là luật chọn từ dữ liệu (ứng viên viết tay, lọc bằng PCA trên train), không phải luật thiết kế (5.2).

## 10. Tệp OWL (TBox)

`results/v1_struct/ontology/finreflectkg_sub.ttl` (Turtle, OWL 2), sinh bằng `python -I scripts/ontology_export.py` từ đặc tả, dùng `rdflib` 7.6 (cài vào env `finkg`, người dùng đồng ý); đầu ra tất định, đọc lại và kiểm (`export_summary.json`: 13 lớp, 22 quan hệ, 15 câu hỏi năng lực, 20 ánh xạ FIBO; 342 bộ ba sau khi thêm hai tiên đề nghịch đảo của D91, trước đó 338). Mở được bằng Protégé. Chỉ có lược đồ, **không** có dữ liệu (ABox).

Lựa chọn mô hình hóa:
- **Miền dự định ghi bằng `schema:domainIncludes` / `schema:rangeIncludes`**, không dùng `rdfs:domain` / `rdfs:range`. Trong OWL, `rdfs:range` không phải ràng buộc mà là luật suy kiểu: mọi đuôi của cạnh không tuân thủ (ví dụ 59% cạnh `involved_in`, mục 3.4) sẽ bị suy thành `Event`, và cùng tiên đề rời nhau thì KG thành không nhất quán. Cách ghi mềm khớp với mục 5.3 ("chỉ ghi và đo, không áp"). Phía mở không có tiên đề, chỉ có ghi chú.
- **Nghĩa tách khỏi bằng chứng:** `skos:definition` chỉ ghi nghĩa của quan hệ; cách một cạnh được chứng minh (với `has_subsidiary`: dòng EX-21 và tiêu chí chấm D73 (8)(b) nguyên văn, mục 3.3) ghi riêng bằng thuộc tính chú thích `fkg:evidenceCriterion`.
- `owl:FunctionalProperty` cho ba quan hệ GICS (hàm theo nghĩa và theo cách dựng); `listed_on` **không** khai báo hàm vì có niêm yết kép.
- `owl:SymmetricProperty` cho `competes_with`, `partners_with` (đúng theo nghĩa; KG không sinh cạnh ngược, ghi chú kèm); `owl:TransitiveProperty` cho `has_subsidiary` (chỉ ứng viên). Các tiên đề đối xứng và bắc cầu đúng **theo nghĩa**; dữ liệu lưu **không** đóng dưới chúng (ví dụ cạnh ngược `competes_with` chỉ có ở 0,18 cặp nộp–nộp), và mọi số đo ở 3.4 tính trên dữ liệu lưu, không trên bao đóng mà bộ suy luận OWL sẽ sinh nếu nạp KG cùng tệp này.
- `owl:inverseOf` cho hai cặp (thêm ở D91 (1), 2026-11-11; khóa `inverse_of`, `inverse_of_m2`, `inverse_canonical` của đặc tả): `regulates` ⇄ `subject_to` (mức gộp M1, M2) và `impacts` ⇄ `impacted_by` (chỉ mức M2). Đây là tiên đề **theo nghĩa của tên**; tầng ký hiệu của hệ thống hỏi đáp bản mới đọc chính các khóa này để dựng đồ thị gộp trong bộ nhớ (`src/finhrm/kg/merged.py`), KG lưu không đổi. Dữ liệu nguồn **không** ủng hộ tiên đề thứ hai về mặt thống kê (`impacted_impacts` PCA 0,001), và mẫu kiểm D91 (d) (một lượt đọc, do mô hình, không có người) cho thấy cạnh `impacts` gốc chỉ đúng 5/30, `impacted_by` 27/30, `regulates` 8/20, `subject_to` 8/20: gộp soi gương cả lỗi có sẵn của cạnh gốc sang chiều kia.
- Phân cấp: Authority ⊑ Organization, Company ⊑ Organization, Filer ⊑ Company; không có lớp Agent (nhóm `agent` của đặc tả ánh xạ sang Organization).
- Rời nhau (`owl:AllDisjointClasses`): {Organization, Place, Goods, Event, Market, Classification}, {FreeSector, GICSSector, GICSSubIndustry}. Company và Authority **không** khai rời nhau: hai họ tách theo mã nút, không theo nghĩa (2.1).
- Không gian tên `https://finhrm-kg.example/ontology#` là **tạm** (miền `.example`, không phân giải được); đổi khi công bố.

**Kiểm hồ sơ OWL 2 DL và suy luận** (`python -I scripts/ontology_dl_check.py`; ROBOT 1.9.11 cố định theo sha256, HermiT đi kèm, Java 25; tóm tắt ở khóa `dl_check` của `export_summary.json`; thiết kế và kỳ vọng ghi trước, ghi chú "điểm 5" dưới D73):
- `validate-profile --profile DL` trước khi sửa: **72 vi phạm**, cùng một loại: thuộc tính chú thích chưa khai báo (`skos:definition`, `skos:note`, bốn thuộc tính ánh xạ SKOS, ba thuộc tính `dcterms:*`; `robot_profile_before.txt`). Sau khi khai `owl:AnnotationProperty` cho mọi thuộc tính `skos:*`, `dcterms:*` được dùng: **0 vi phạm**, tệp thuộc OWL 2 DL (`robot_profile_after.txt`). Dự đoán ghi trước rằng `xsd:date` ở `dcterms:created` sẽ bị báo là **sai**: ROBOT không báo, nên giữ nguyên.
- HermiT trên TBox: nhất quán, không lớp hay thuộc tính nào không thỏa được (`robot_reason.txt`).
- **ABox mẫu** (`dl_check/`, seed 20261112): 300 cạnh (250 rút đều từ `v1_struct` + 50 cạnh `involved_in` có đuôi không phải sự kiện), 502 cá thể, 69 cạnh không tuân thủ miền dự định. Bản A (TBox như xuất, `schema:domainIncludes`): **nhất quán**. Bản B (đối chứng: `rdfs:domain`/`rdfs:range` + tiên đề rời nhau): **không nhất quán**; giải thích của HermiT (`explain_B.md`) gồm một cạnh `depends_on` có đầu là một địa danh, tiên đề miền xác định Company và tiên đề rời nhau Organization–Place (sau khi thêm tiên đề nghịch đảo của D91, lời giải thích HermiT đưa ra là một cạnh `subject_to` có đuôi là một địa danh, đi qua `regulates` nghịch đảo của `subject_to` và miền Authority của `regulates`; kết luận của cả ba bản không đổi: 0 vi phạm hồ sơ DL, HermiT nhất quán, A nhất quán, B không, C nhất quán). Bản C (như B, chỉ 231 cạnh tuân thủ): nhất quán. Đúng cả ba kỳ vọng ghi trước: chính các cạnh không tuân thủ, không phải bản thân TBox, làm bản `rdfs:range` mất nhất quán; đây là minh họa cho lựa chọn `schema:domainIncludes` ở trên, không phải phép đo có cổng.
